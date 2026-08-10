import re
import unicodedata
import uuid
from datetime import datetime, timezone
from typing import Dict
import redis.asyncio as redis
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.db.models.organization import Organization, OrgMembership, OrgRole
from app.db.models.user import User, UserRole
from app.db.redis import blacklist_jti, is_jti_blacklisted
from app.schemas.auth import TokenResponse, UserLogin, UserRegister


def generate_slug(text: str) -> str:
    """Generate a URL-friendly slug from string."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    slug = re.sub(r"[-\s]+", "-", text)
    return slug or "org"


class AuthService:
    @staticmethod
    async def register_user(db: AsyncSession, payload: UserRegister) -> TokenResponse:
        # 1. Check for existing user with duplicate email
        result = await db.execute(select(User).where(User.email == payload.email))
        existing_user = result.scalar_one_or_none()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

        # 2. Generate unique slug for organization
        base_slug = generate_slug(payload.org_name)
        slug = base_slug
        slug_check = await db.execute(select(Organization).where(Organization.slug == slug))
        if slug_check.scalar_one_or_none():
            slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"

        # 3. Create Organization, User, and OrgMembership atomically
        organization = Organization(
            name=payload.org_name,
            slug=slug,
        )
        db.add(organization)
        await db.flush()  # Ensures organization.id is populated

        user = User(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name,
            role=UserRole.ADMIN,
            org_id=organization.id,
            is_active=True,
        )
        db.add(user)
        await db.flush()  # Ensures user.id is populated

        membership = OrgMembership(
            org_id=organization.id,
            user_id=user.id,
            role=OrgRole.OWNER,
        )
        db.add(membership)

        await db.commit()
        await db.refresh(user)

        # 4. Issue access and refresh tokens
        access_token = create_access_token(
            user_id=user.id,
            org_id=user.org_id,
            role=user.role.value if isinstance(user.role, UserRole) else str(user.role),
        )
        refresh_token = create_refresh_token(
            user_id=user.id,
            org_id=user.org_id,
            role=user.role.value if isinstance(user.role, UserRole) else str(user.role),
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )

    @staticmethod
    async def authenticate_user(db: AsyncSession, payload: UserLogin) -> TokenResponse:
        # 1. Query user by email
        result = await db.execute(select(User).where(User.email == payload.email))
        user = result.scalar_one_or_none()

        # 2. Verify password with generic failure message to prevent email enumeration
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Inactive user account",
            )

        # 3. Issue access and refresh tokens
        role_str = user.role.value if isinstance(user.role, UserRole) else str(user.role)
        access_token = create_access_token(
            user_id=user.id,
            org_id=user.org_id,
            role=role_str,
        )
        refresh_token = create_refresh_token(
            user_id=user.id,
            org_id=user.org_id,
            role=role_str,
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )

    @staticmethod
    async def refresh_access_token(
        db: AsyncSession,
        redis_client: redis.Redis,
        refresh_token: str,
    ) -> TokenResponse:
        # 1. Decode token
        payload = decode_token(refresh_token)

        # 2. Check token type
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 3. Check Redis blacklist for JTI
        jti = payload.get("jti")
        if jti and await is_jti_blacklisted(redis_client, jti):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been revoked",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 4. Fetch user
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        result = await db.execute(select(User).where(User.id == user_uuid))
        user = result.scalar_one_or_none()

        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 5. Generate new access token
        role_str = user.role.value if isinstance(user.role, UserRole) else str(user.role)
        new_access_token = create_access_token(
            user_id=user.id,
            org_id=user.org_id,
            role=role_str,
        )

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )

    @staticmethod
    async def logout_user(redis_client: redis.Redis, refresh_token: str) -> Dict[str, str]:
        # 1. Decode refresh token
        payload = decode_token(refresh_token)

        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token type for logout",
            )

        jti = payload.get("jti")
        exp = payload.get("exp")

        if not jti or not exp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token claims",
            )

        # 2. Calculate remaining lifetime (TTL)
        now_ts = int(datetime.now(timezone.utc).timestamp())
        remaining_ttl = exp - now_ts

        # 3. Add JTI to Redis blacklist
        if remaining_ttl > 0:
            await blacklist_jti(redis_client, jti, remaining_ttl)

        return {"message": "Logged out"}
