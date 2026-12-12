"""JSON endpoints for the signed-in user."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from src.database.models import User
from src.schemas.users import UserResponse
from src.utils.auth import get_current_user

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
def api_me(user: User | None = Depends(get_current_user)):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    return UserResponse.model_validate(user)
