from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import SessionDep, get_current_user, get_optional_current_user
from app.models import User
from app.modules.movie.schemas import MovieCreateWithMetadata
from app.modules.movie.service import (
    create_movie,
    get_movie_detail,
    get_movies,
    get_new_releases,
    get_popular_movies,
    get_similar_movies,
    get_top_rated_movies,
    get_trending_movies,
    search_movies,
)


movie_router = APIRouter(prefix="/movies", tags=["Movies"])
home_router = APIRouter(prefix="/home", tags=["Home"])


# ── Movie endpoints ───────────────────────────────────────────────────────────

@movie_router.post("", status_code=201)
def create(
    data: MovieCreateWithMetadata,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return create_movie(data, session, current_user)


@movie_router.get("")
def list_movies(
    session: SessionDep,
    skip: int = 0,
    limit: int = Query(default=20, le=100),
):
    return get_movies(skip, limit, session)


@movie_router.get("/search")
def search(
    query: str,
    session: SessionDep,
    limit: int = Query(default=10, le=50),
):
    return search_movies(query, session, limit)


@movie_router.get("/{movie_id}")
def detail(
    movie_id: str,
    session: SessionDep,
    current_user: Annotated[User | None, Depends(get_optional_current_user)],
):
    return get_movie_detail(movie_id, session, current_user)


@movie_router.get("/{movie_id}/similar")
def similar(
    movie_id: str,
    session: SessionDep,
    limit: int = Query(default=10, le=50),
):
    return get_similar_movies(movie_id, session, limit)


# ── Home section endpoints ────────────────────────────────────────────────────

@home_router.get("/new-releases")
def new_releases(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
    skip: int = 0,
):
    return get_new_releases(session=session, limit=limit, skip=skip)


@home_router.get("/top-rated")
def top_rated(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
    skip: int = 0,
):
    return get_top_rated_movies(session=session, limit=limit, skip=skip)


@home_router.get("/popular")
def popular(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
    skip: int = 0,
):
    return get_popular_movies(session=session, limit=limit, skip=skip)


@home_router.get("/trending")
def trending(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
    skip: int = 0,
):
    return get_trending_movies(session=session, limit=limit, skip=skip)


@home_router.get("/sections")
def home_sections(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
):
    return {
        "new_releases": get_new_releases(session=session, limit=limit, skip=0),
        "top_rated": get_top_rated_movies(session=session, limit=limit, skip=0),
        "popular": get_popular_movies(session=session, limit=limit, skip=0),
        "trending": get_trending_movies(session=session, limit=limit, skip=0),
    }
