from datetime import timedelta
import pytest
from httpx import AsyncClient
from app.core.security import create_access_token


def get_error_message(response) -> str:
    data = response.json()
    if "error" in data and "message" in data["error"]:
        return data["error"]["message"]
    return data.get("detail", "")


@pytest.mark.asyncio
async def test_register_user_success(client: AsyncClient):
    payload = {
        "email": "owner@acme.com",
        "password": "securepassword123",
        "full_name": "Alice Smith",
        "org_name": "Acme Inc",
    }
    response = await client.post("/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_register_duplicate_email_409(client: AsyncClient):
    payload = {
        "email": "duplicate@acme.com",
        "password": "password123",
        "full_name": "Bob Marley",
        "org_name": "Reggae Ltd",
    }
    resp1 = await client.post("/auth/register", json=payload)
    assert resp1.status_code == 201

    resp2 = await client.post("/auth/register", json=payload)
    assert resp2.status_code == 409
    assert get_error_message(resp2) == "Email already registered"


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    reg_payload = {
        "email": "loginuser@acme.com",
        "password": "mypassword123",
        "full_name": "Charlie Brown",
        "org_name": "Peanuts Corp",
    }
    await client.post("/auth/register", json=reg_payload)

    login_payload = {
        "email": "loginuser@acme.com",
        "password": "mypassword123",
    }
    response = await client.post("/auth/login", json=login_payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_login_wrong_password_401(client: AsyncClient):
    reg_payload = {
        "email": "user1@acme.com",
        "password": "correctpassword",
        "full_name": "User One",
        "org_name": "Org One",
    }
    await client.post("/auth/register", json=reg_payload)

    login_payload = {
        "email": "user1@acme.com",
        "password": "wrongpassword",
    }
    response = await client.post("/auth/login", json=login_payload)
    assert response.status_code == 401
    assert get_error_message(response) == "Invalid credentials"


@pytest.mark.asyncio
async def test_login_nonexistent_email_401(client: AsyncClient):
    login_payload = {
        "email": "nonexistent@acme.com",
        "password": "anypassword",
    }
    response = await client.post("/auth/login", json=login_payload)
    assert response.status_code == 401
    assert get_error_message(response) == "Invalid credentials"


@pytest.mark.asyncio
async def test_refresh_token_success(client: AsyncClient):
    reg_payload = {
        "email": "refreshuser@acme.com",
        "password": "password123",
        "full_name": "Dave Developer",
        "org_name": "Dev Corp",
    }
    reg_resp = await client.post("/auth/register", json=reg_payload)
    refresh_token = reg_resp.json()["refresh_token"]

    response = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


@pytest.mark.asyncio
async def test_logout_blacklists_token(client: AsyncClient):
    reg_payload = {
        "email": "logoutuser@acme.com",
        "password": "password123",
        "full_name": "Eve Security",
        "org_name": "Sec Inc",
    }
    reg_resp = await client.post("/auth/register", json=reg_payload)
    refresh_token = reg_resp.json()["refresh_token"]

    # Logout
    logout_resp = await client.post("/auth/logout", json={"refresh_token": refresh_token})
    assert logout_resp.status_code == 200
    assert logout_resp.json()["message"] == "Logged out"

    # Attempt to refresh using blacklisted token -> 401
    refresh_resp = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh_resp.status_code == 401
    assert get_error_message(refresh_resp) == "Token has been revoked"


@pytest.mark.asyncio
async def test_get_users_me_success(client: AsyncClient):
    reg_payload = {
        "email": "meuser@acme.com",
        "password": "password123",
        "full_name": "Frank User",
        "org_name": "Frank Org",
    }
    reg_resp = await client.post("/auth/register", json=reg_payload)
    access_token = reg_resp.json()["access_token"]

    headers = {"Authorization": f"Bearer {access_token}"}
    response = await client.get("/users/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "meuser@acme.com"
    assert data["full_name"] == "Frank User"
    assert data["role"] == "admin"
    assert data["org_id"] is not None


@pytest.mark.asyncio
async def test_get_users_me_missing_token_401(client: AsyncClient):
    response = await client.get("/users/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_users_me_expired_token_401(client: AsyncClient):
    reg_payload = {
        "email": "expireduser@acme.com",
        "password": "password123",
        "full_name": "Grace Hopper",
        "org_name": "Grace Org",
    }
    reg_resp = await client.post("/auth/register", json=reg_payload)

    access_token = reg_resp.json()["access_token"]
    me_resp = await client.get("/users/me", headers={"Authorization": f"Bearer {access_token}"})
    user_id = me_resp.json()["id"]
    org_id = me_resp.json()["org_id"]

    # Create expired access token (-10 seconds)
    expired_token = create_access_token(
        user_id=user_id,
        org_id=org_id,
        role="admin",
        expires_delta=timedelta(seconds=-10),
    )

    response = await client.get("/users/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert response.status_code == 401
    assert get_error_message(response) == "Token has expired"
