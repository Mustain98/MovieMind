from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import SessionDep, get_current_user
from app.models import User
from app.modules.recommendation.service import get_personalized_recommendations


router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("/personalized")
def personalized(
    session: SessionDep,
    user: Annotated[User, Depends(get_current_user)],
    limit: int = Query(default=10, le=50),
    days: int = Query(default=7, ge=1, le=30),
):
    return get_personalized_recommendations(
        session=session,
        user_id=user.id,
        limit=limit,
        days=days,
    )
