from fastapi import HTTPException, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.models import (
    Movie,
    Genre,
    Keyword,
    Person,
    MovieCast,
    MovieDirector,
    MovieGenre,
    MovieKeyword,
)

from app.schemas.movie import MovieCreateWithMetadata
from app.services.metadata_service import (
    create_get_genre,
    get_create_keyword,
    get_or_create_person,
)
from app.services.embedding_service import upsert_movie_embedding


def build_embedding_text_from_movie(movie: Movie) -> str:
    genres = [genre.name for genre in movie.genres]
    keywords = [keyword.name for keyword in movie.keywords]

    directors = [
        director.person.name
        for director in movie.director_links
        if director.person
    ]

    cast = [
        cast_member.person.name
        for cast_member in movie.cast_members
        if cast_member.person
    ]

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


def get_movie_with_relations(session: Session, movie_id: int) -> Movie | None:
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


def create_movie_with_metadata(
    session: Session,
    data: MovieCreateWithMetadata,
) -> Movie:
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

        movie_genre = MovieGenre(
            movie_id=movie.id,
            genre_id=genre.id,
        )
        session.add(movie_genre)

    for keyword_name in data.keywords:
        keyword = get_create_keyword(session, keyword_name)

        movie_keyword = MovieKeyword(
            movie_id=movie.id,
            keyword_id=keyword.id,
        )
        session.add(movie_keyword)

    for director_name in data.directors:
        person = get_or_create_person(session, director_name)

        director = MovieDirector(
            movie_id=movie.id,
            person_id=person.id,
        )
        session.add(director)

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

        cast = MovieCast(
            movie_id=movie.id,
            person_id=person.id,
            character_name=character_name,
            cast_order=cast_order,
        )
        session.add(cast)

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
            "genres": [genre.name for genre in movie_with_relations.genres],
        },
    )

    return movie_with_relations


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
        "genres": [
            {
                "id": genre.id,
                "name": genre.name,
            }
            for genre in movie.genres
        ],
        "keywords": [
            {
                "id": keyword.id,
                "name": keyword.name,
            }
            for keyword in movie.keywords
        ],
        "directors": [
            {
                "id": director.person.id,
                "name": director.person.name,
                "profile_url": director.person.profile_url,
            }
            for director in movie.director_links
            if director.person
        ],
        "cast": [
            {
                "person": {
                    "id": cast_member.person.id,
                    "name": cast_member.person.name,
                    "profile_url": cast_member.person.profile_url,
                },
                "character_name": cast_member.character_name,
                "cast_order": cast_member.cast_order,
            }
            for cast_member in movie.cast_members
            if cast_member.person
        ],
    }