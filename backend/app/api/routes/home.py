from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import SessionDep, get_current_user
from app.models import User
from app.services.general_movie_filter_service import (
    get_new_releases,
    get_top_rated_movies,
    get_popular_movies,
    get_trending_movies,
)
from app.services.recommendation_service import (
    get_personalized_recommendations,
)


router = APIRouter(prefix="/home", tags=["Home"])


@router.get("/new-releases")
def new_releases(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
    skip: int = 0,
):
    return get_new_releases(session=session, limit=limit, skip=skip)

@router.get("/top-rated")
def top_rated_movies(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
    skip: int = 0,
):
    return get_top_rated_movies(session=session, limit=limit, skip=skip)

@router.get("/popular")
def popular_movies(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
    skip: int = 0,
):
    return get_popular_movies(session=session, limit=limit, skip=skip)

@router.get("/trending")
def trending_movies(
    session: SessionDep,
    limit: int = Query(default=10, le=50),
    skip: int = 0,
):
    return get_trending_movies(session=session, limit=limit, skip=skip)

@router.get("/sections")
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

@router.get("/personalized")
def personalized_recommendation(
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
