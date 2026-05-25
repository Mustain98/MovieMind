from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.api.deps import get_current_user
from app.core.database import get_session

from app.models import(
    Movie,
    User,
    MovieCast,
    MovieDirector
)
from app.schemas.movie import MovieCreateWithMetadata
from app.services.embedding_service import (
    get_movie_vector,
    search_movies_by_text,
    search_similar_movies_by_vector,
)
from app.services.movie_service import (
    create_movie_with_metadata,
    get_movie_with_relations,
    serialize_movie_detail,
)

def create_movie_controller(data:MovieCreateWithMetadata,session:Session,user:User):
    if not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can create movies",
        )

    movie = create_movie_with_metadata(session, data)

    return serialize_movie_detail(movie)

def get_movies_controller(skip:int,limit:int,session:Session):
    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .offset(skip)
        .limit(limit)
    )

    movies = session.exec(statement).all()

    return movies

def search_movies_controller(query:str,session:Session,limit:int):
    results = search_movies_by_text(query=query, limit=limit)

    movie_ids = [result.payload["movie_id"] for result in results]

    if not movie_ids:
        return []

    statement = select(Movie).where(Movie.id.in_(movie_ids))
    movies = session.exec(statement).all()

    movie_map = {movie.id: movie for movie in movies}

    response = []

    for result in results:
        movie_id = result.payload["movie_id"]
        movie = movie_map.get(movie_id)

        if movie:
            response.append(
                {
                    "id": movie.id,
                    "title": movie.title,
                    "overview": movie.overview,
                    "release_year": movie.release_year,
                    "poster_url": movie.poster_url,
                    "average_rating": movie.average_rating,
                    "rating_count": movie.rating_count,
                    "score": result.score,
                    "genres": result.payload.get("genres", []),
                }
            )

    return response

def get_movie_detail_controller(movie_id:str,session:Session):
    movie = get_movie_with_relations(session, movie_id)

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    movie.view_count += 1
    session.add(movie)
    session.commit()
    session.refresh(movie)

    movie = get_movie_with_relations(session, movie_id)

    return serialize_movie_detail(movie)

def get_similar_movies_controller(movie_id:str,session:Session,limit:int):
    source_movie = session.get(Movie, movie_id)

    if not source_movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    vector = get_movie_vector(movie_id)

    if vector is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie embedding not found",
        )

    results = search_similar_movies_by_vector(
        vector=vector,
        limit=limit + 1,
    )

    filtered_results = [
        result for result in results
        if result.payload.get("movie_id") != movie_id
    ][:limit]

    movie_ids = [
        result.payload["movie_id"]
        for result in filtered_results
    ]

    if not movie_ids:
        return {
            "source_movie_id": movie_id,
            "source_title": source_movie.title,
            "items": [],
        }

    statement = select(Movie).where(Movie.id.in_(movie_ids))
    movies = session.exec(statement).all()

    movie_map = {movie.id: movie for movie in movies}

    items = []

    for result in filtered_results:
        similar_movie_id = result.payload["movie_id"]
        movie = movie_map.get(similar_movie_id)

        if movie:
            items.append(
                {
                    "movie_id": movie.id,
                    "title": movie.title,
                    "overview": movie.overview,
                    "poster_url": movie.poster_url,
                    "release_year": movie.release_year,
                    "average_rating": movie.average_rating,
                    "rating_count": movie.rating_count,
                    "genres": result.payload.get("genres", []),
                    "score": result.score,
                    "reason": f"Similar to {source_movie.title}",
                }
            )

    return {
        "source_movie_id": movie_id,
        "source_title": source_movie.title,
        "items": items,
    }