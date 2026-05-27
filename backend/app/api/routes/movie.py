from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session

from app.api.deps import get_current_user, get_optional_current_user
from app.core.database import get_session
from app.models import User
from app.schemas.comment import CommentCreate, CommentRead
from app.schemas.movie import MovieCreateWithMetadata

from app.controllers.movie_controller import (
    create_movie_controller,
    get_movies_controller,
    search_movies_controller,
    get_movie_detail_controller,
    get_similar_movies_controller,
    rate_movie_controller,
    add_to_watchlist_controller,
    get_movies_from_watchlist,
    remove_from_watchlist_controller,
    create_comment_controller,
    get_movie_comments_controller,
    delete_comment_controller,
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

@router.get("/watchlist/me")
def get_my_watchlist(
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return get_movies_from_watchlist(session, current_user)

@router.get("/{movie_id}")
def get_movie_detail(
    movie_id: str,
    session: SessionDep,
    current_user: Annotated[User | None, Depends(get_optional_current_user)],
):
    return get_movie_detail_controller(movie_id, session, current_user)

@router.get("/{movie_id}/similar")
def get_similar_movies(
    movie_id: str,
    session: SessionDep,
    limit: int = Query(default=10, le=50),
):
    return get_similar_movies_controller(movie_id, session, limit)

@router.post("/{movie_id}/rate")
def rate_movie(
    movie_id: str,
    rating: int,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return rate_movie_controller(movie_id, rating, session, current_user)

@router.post("/{movie_id}/watchlist")
def add_to_watchlist(
    movie_id: str,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return add_to_watchlist_controller(movie_id, session, current_user)

@router.delete("/{movie_id}/watchlist")
def remove_from_watchlist(
    movie_id: str,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return remove_from_watchlist_controller(movie_id, session, current_user)

@router.post(
    "/{movie_id}/comments",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(
    movie_id: str,
    data: CommentCreate,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return create_comment_controller(movie_id, data, session, current_user)

@router.get("/{movie_id}/comments", response_model=list[CommentRead])
def get_movie_comments(
    movie_id: str,
    session: SessionDep,
):
    return get_movie_comments_controller(movie_id, session)

@router.delete("/comments/{comment_id}")
def delete_comment(
    comment_id: str,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return delete_comment_controller(comment_id, session, current_user)
