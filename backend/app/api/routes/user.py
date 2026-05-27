from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user, get_optional_current_user
from app.models.user import User
from app.schemas.user import UserRead


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserRead)
def get_me(
    current_user: Annotated[User, Depends(get_current_user)]
):
    return current_user


@router.get("/status")
def user_status(
    current_user: Annotated[User | None, Depends(get_optional_current_user)]
):
    if current_user:
        return {
            "is_authenticated": True,
            "user": {
                "id": current_user.id,
                "username": current_user.username,
                "email": current_user.email,
                "is_superuser": current_user.is_superuser,
            },
        }

    return {
        "is_authenticated": False,
        "user": None,
        "message": "Guest user",
    }
