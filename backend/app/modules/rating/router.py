from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import SessionDep, get_current_user
from app.models import User
from app.modules.rating.service import rate_movie


router = APIRouter(prefix="/movies", tags=["Ratings"])


@router.post("/{movie_id}/rate")
def rate(
    movie_id: str,
    rating: int,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return rate_movie(movie_id, rating, session, current_user)
