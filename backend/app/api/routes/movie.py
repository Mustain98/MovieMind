from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session

from app.api.deps import get_current_user
from app.core.database import get_session
from app.models import User
from app.schemas.movie import MovieCreateWithMetadata

from app.controllers.movie_controller import (
    create_movie_controller,
    get_movies_controller,
    search_movies_controller,
    get_movie_detail_controller,
    get_similar_movies_controller,
)


router = APIRouter(prefix="/movies", tags=["Movies"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_movie(
    data: MovieCreateWithMetadata,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return create_movie_controller(data, session, current_user)


@router.get("")
def get_movies(
    session: SessionDep,
    skip: int = 0,
    limit: int = Query(default=20, le=100),
):
    return get_movies_controller(skip, limit, session)


@router.get("/search")
def search_movies(
    query: str,
    session: SessionDep,
    limit: int = Query(default=10, le=50),
):
    return search_movies_controller(query, session, limit)


@router.get("/{movie_id}")
def get_movie_detail(
    movie_id: str,
    session: SessionDep,
):
    return get_movie_detail_controller(movie_id, session)


@router.get("/{movie_id}/similar")
def get_similar_movies(
    movie_id: str,
    session: SessionDep,
    limit: int = Query(default=10, le=50),
):
    return get_similar_movies_controller(movie_id, session, limit)