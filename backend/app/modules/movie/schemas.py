from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class GenreCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class GenreRead(BaseModel):
    id: str
    name: str


class KeywordCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class KeywordRead(BaseModel):
    id: str
    name: str


class PersonCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    profile_url: Optional[str] = None


class PersonRead(BaseModel):
    id: str
    name: str
    profile_url: Optional[str] = None


class CastMemberCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    character_name: Optional[str] = None
    cast_order: Optional[int] = None
    profile_url: Optional[str] = None


class CastMemberRead(BaseModel):
    person: PersonRead
    character_name: Optional[str] = None
    cast_order: Optional[int] = None


class MovieCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    overview: str = Field(min_length=1)

    release_year: Optional[int] = None
    runtime_minutes: Optional[int] = None

    poster_url: Optional[str] = None
    trailer_url: Optional[str] = None


class MovieCreateWithMetadata(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    overview: str = Field(min_length=1)

    release_year: Optional[int] = None
    runtime_minutes: Optional[int] = None

    poster_url: Optional[str] = None
    trailer_url: Optional[str] = None

    genres: list[str] = []
    keywords: list[str] = []
    directors: list[str] = []
    cast: list[CastMemberCreate] = []


class MovieUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    overview: Optional[str] = Field(default=None, min_length=1)

    release_year: Optional[int] = None
    runtime_minutes: Optional[int] = None

    poster_url: Optional[str] = None
    trailer_url: Optional[str] = None

    is_active: Optional[bool] = None


class MovieRead(BaseModel):
    id: str
    title: str
    overview: str

    release_year: Optional[int] = None
    runtime_minutes: Optional[int] = None

    poster_url: Optional[str] = None
    trailer_url: Optional[str] = None

    average_rating: float
    rating_count: int

    popularity_score: float
    view_count: int

    is_active: bool
    created_at: datetime


class MovieDetailRead(MovieRead):
    genres: list[GenreRead] = []
    keywords: list[KeywordRead] = []
    directors: list[PersonRead] = []
    cast: list[CastMemberRead] = []


class MovieSearchResult(BaseModel):
    id: str
    title: str
    overview: str

    release_year: Optional[int] = None
    poster_url: Optional[str] = None

    genres: list[str] = []

    average_rating: float
    rating_count: int

    score: Optional[float] = None


class MovieEmbeddingText(BaseModel):
    movie_id: str
    text: str


def build_movie_embedding_text(
    movie: MovieRead,
    genres: list[str],
    keywords: list[str],
    directors: list[str],
    cast: list[str],
) -> str:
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
