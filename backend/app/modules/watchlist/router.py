from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import SessionDep, get_current_user
from app.models import User
from app.modules.watchlist.service import add_to_watchlist, get_user_watchlist, remove_from_watchlist


router = APIRouter(prefix="/movies", tags=["Watchlist"])


@router.get("/watchlist/me")
def get_my_watchlist(
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return get_user_watchlist(session, current_user)


@router.post("/{movie_id}/watchlist")
def add_watchlist(
    movie_id: str,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return add_to_watchlist(movie_id, session, current_user)


@router.delete("/{movie_id}/watchlist")
def remove_watchlist(
    movie_id: str,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return remove_from_watchlist(movie_id, session, current_user)
