from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user
from app.db.models.user import User
from app.schemas.user import UserResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current authenticated user profile",
)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """Return profile details for the currently logged in user."""
    return current_user
