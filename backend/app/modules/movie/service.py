from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.models import (
    Genre,
    Keyword,
    Movie,
    MovieCast,
    MovieDirector,
    MovieGenre,
    MovieKeyword,
    Person,
    User,
)
from app.modules.movie.schemas import MovieCreateWithMetadata
from app.services.embedding_service import (
    get_movie_vector,
    search_movies_by_text,
    search_similar_movies_by_vector,
    upsert_movie_embedding,
)
from app.services.event_sentiment_service import log_movie_view_event
from app.services.metadata_service import (
    create_get_genre,
    get_create_keyword,
    get_or_create_person,
)


def get_movie_with_relations(session: Session, movie_id: str) -> Movie | None:
    statement = (
        select(Movie)
        .where(Movie.id == movie_id)
        .options(
            selectinload(Movie.genres),
            selectinload(Movie.keywords),
            selectinload(Movie.cast_members).selectinload(MovieCast.person),
            selectinload(Movie.director_links).selectinload(MovieDirector.person),
        )
    )
    return session.exec(statement).first()


def build_embedding_text_from_movie(movie: Movie) -> str:
    genres = [genre.name for genre in movie.genres]
    keywords = [keyword.name for keyword in movie.keywords]
    directors = [d.person.name for d in movie.director_links if d.person]
    cast = [c.person.name for c in movie.cast_members if c.person]

    return f"""
Title: {movie.title}
Genres: {", ".join(genres)}
Overview: {movie.overview}
Directors: {", ".join(directors)}
Cast: {", ".join(cast)}
Keywords: {", ".join(keywords)}
Release Year: {movie.release_year or ""}
Average Rating: {movie.average_rating}
"""


def serialize_movie_detail(movie: Movie) -> dict:
    return {
        "id": movie.id,
        "title": movie.title,
        "overview": movie.overview,
        "release_year": movie.release_year,
        "runtime_minutes": movie.runtime_minutes,
        "poster_url": movie.poster_url,
        "trailer_url": movie.trailer_url,
        "average_rating": movie.average_rating,
        "rating_count": movie.rating_count,
        "popularity_score": movie.popularity_score,
        "view_count": movie.view_count,
        "is_active": movie.is_active,
        "created_at": movie.created_at,
        "genres": [{"id": g.id, "name": g.name} for g in movie.genres],
        "keywords": [{"id": k.id, "name": k.name} for k in movie.keywords],
        "directors": [
            {"id": d.person.id, "name": d.person.name, "profile_url": d.person.profile_url}
            for d in movie.director_links
            if d.person
        ],
        "cast": [
            {
                "person": {
                    "id": c.person.id,
                    "name": c.person.name,
                    "profile_url": c.person.profile_url,
                },
                "character_name": c.character_name,
                "cast_order": c.cast_order,
            }
            for c in movie.cast_members
            if c.person
        ],
    }


def create_movie_with_metadata(session: Session, data: MovieCreateWithMetadata) -> Movie:
    movie = Movie(
        title=data.title,
        overview=data.overview,
        release_year=data.release_year,
        runtime_minutes=data.runtime_minutes,
        poster_url=data.poster_url,
        trailer_url=data.trailer_url,
    )

    session.add(movie)
    session.flush()

    for genre_name in data.genres:
        genre = create_get_genre(session, genre_name)
        session.add(MovieGenre(movie_id=movie.id, genre_id=genre.id))

    for keyword_name in data.keywords:
        keyword = get_create_keyword(session, keyword_name)
        session.add(MovieKeyword(movie_id=movie.id, keyword_id=keyword.id))

    for director_name in data.directors:
        person = get_or_create_person(session, director_name)
        session.add(MovieDirector(movie_id=movie.id, person_id=person.id))

    for index, cast_item in enumerate(data.cast):
        if isinstance(cast_item, str):
            person_name = cast_item
            character_name = None
            cast_order = index + 1
        else:
            person_name = cast_item.name
            character_name = cast_item.character_name
            cast_order = cast_item.cast_order or index + 1

        person = get_or_create_person(session, person_name)
        session.add(MovieCast(
            movie_id=movie.id,
            person_id=person.id,
            character_name=character_name,
            cast_order=cast_order,
        ))

    session.commit()

    movie_with_relations = get_movie_with_relations(session, movie.id)

    if not movie_with_relations:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Movie created but could not be loaded",
        )

    embedding_text = build_embedding_text_from_movie(movie_with_relations)
    upsert_movie_embedding(
        movie_id=movie_with_relations.id,
        text=embedding_text,
        payload={
            "movie_id": movie_with_relations.id,
            "title": movie_with_relations.title,
            "overview": movie_with_relations.overview,
            "release_year": movie_with_relations.release_year,
            "poster_url": movie_with_relations.poster_url,
            "genres": [g.name for g in movie_with_relations.genres],
        },
    )

    return movie_with_relations


def create_movie(data: MovieCreateWithMetadata, session: Session, user: User) -> dict:
    if not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can create movies",
        )
    movie = create_movie_with_metadata(session, data)
    return serialize_movie_detail(movie)


def get_movies(skip: int, limit: int, session: Session) -> list[Movie]:
    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .offset(skip)
        .limit(limit)
    )
    return session.exec(statement).all()


def search_movies(query: str, session: Session, limit: int) -> list[dict]:
    results = search_movies_by_text(query=query, limit=limit)
    movie_ids = [r.payload["movie_id"] for r in results]

    if not movie_ids:
        return []

    movies = session.exec(select(Movie).where(Movie.id.in_(movie_ids))).all()
    movie_map = {m.id: m for m in movies}

    response = []
    for result in results:
        movie_id = result.payload["movie_id"]
        movie = movie_map.get(movie_id)
        if movie:
            response.append({
                "id": movie.id,
                "title": movie.title,
                "overview": movie.overview,
                "release_year": movie.release_year,
                "poster_url": movie.poster_url,
                "average_rating": movie.average_rating,
                "rating_count": movie.rating_count,
                "score": result.score,
                "genres": result.payload.get("genres", []),
            })

    return response


def get_movie_detail(movie_id: str, session: Session, user: User | None = None) -> dict:
    movie = get_movie_with_relations(session, movie_id)

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    movie.view_count += 1
    movie.popularity_score = movie.view_count * 1 + movie.rating_count * 2

    session.add(movie)
    log_movie_view_event(session, movie.id, user.id if user else None)
    session.commit()

    movie = get_movie_with_relations(session, movie_id)
    return serialize_movie_detail(movie)


def get_similar_movies(movie_id: str, session: Session, limit: int) -> dict:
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

    results = search_similar_movies_by_vector(vector=vector, limit=limit + 1)
    filtered = [r for r in results if r.payload.get("movie_id") != movie_id][:limit]

    if not filtered:
        return {"source_movie_id": movie_id, "source_title": source_movie.title, "items": []}

    movie_ids = [r.payload["movie_id"] for r in filtered]
    movies = session.exec(select(Movie).where(Movie.id.in_(movie_ids))).all()
    movie_map = {m.id: m for m in movies}

    items = []
    for result in filtered:
        similar_id = result.payload["movie_id"]
        movie = movie_map.get(similar_id)
        if movie:
            items.append({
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
            })

    return {
        "source_movie_id": movie_id,
        "source_title": source_movie.title,
        "items": items,
    }


# ── Home section queries ──────────────────────────────────────────────────────

def get_new_releases(session: Session, limit: int = 10, skip: int = 0) -> list[Movie]:
    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .order_by(Movie.release_year.desc(), Movie.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return session.exec(statement).all()


def get_top_rated_movies(session: Session, limit: int = 10, skip: int = 0) -> list[Movie]:
    rating_score = Movie.average_rating + func.log(1 + Movie.rating_count)
    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .order_by(rating_score.desc())
        .offset(skip)
        .limit(limit)
    )
    return session.exec(statement).all()


def get_popular_movies(session: Session, limit: int = 10, skip: int = 0) -> list[Movie]:
    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .order_by(Movie.popularity_score.desc())
        .offset(skip)
        .limit(limit)
    )
    return session.exec(statement).all()


def get_trending_movies(session: Session, limit: int = 10, skip: int = 0) -> list[Movie]:
    since = datetime.now(timezone.utc) - timedelta(days=7)
    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .where(Movie.created_at >= since)
        .order_by(Movie.popularity_score.desc(), Movie.view_count.desc())
        .offset(skip)
        .limit(limit)
    )
    return session.exec(statement).all()
