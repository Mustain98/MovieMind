import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel, UniqueConstraint


class MovieGenre(SQLModel, table=True):
    __tablename__ = "movie_genres"
    __table_args__ = (
        UniqueConstraint("movie_id", "genre_id", name="unique_movie_genre"),
    )

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))
    movie_id: str = Field(foreign_key="movies.id", index=True)
    genre_id: str = Field(foreign_key="genres.id", index=True)


class MovieKeyword(SQLModel, table=True):
    __tablename__ = "movie_keywords"
    __table_args__ = (
        UniqueConstraint("movie_id", "keyword_id", name="unique_movie_keyword"),
    )

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))
    movie_id: str = Field(foreign_key="movies.id", index=True)
    keyword_id: str = Field(foreign_key="keywords.id", index=True)


class Genre(SQLModel, table=True):
    __tablename__ = "genres"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(index=True, unique=True)

    movies: list["Movie"] = Relationship(
        back_populates="genres",
        link_model=MovieGenre,
    )


class Keyword(SQLModel, table=True):
    __tablename__ = "keywords"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(index=True, unique=True)

    movies: list["Movie"] = Relationship(
        back_populates="keywords",
        link_model=MovieKeyword,
    )


class Person(SQLModel, table=True):
    __tablename__ = "people"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(index=True)
    profile_url: Optional[str] = None

    cast_roles: list["MovieCast"] = Relationship(back_populates="person")
    directed_movies: list["MovieDirector"] = Relationship(back_populates="person")


class Movie(SQLModel, table=True):
    __tablename__ = "movies"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    title: str = Field(index=True)
    overview: str

    release_year: Optional[int] = Field(default=None, index=True)
    runtime_minutes: Optional[int] = None

    poster_url: Optional[str] = None
    trailer_url: Optional[str] = None

    average_rating: float = Field(default=0.0, index=True)
    rating_count: int = Field(default=0)

    popularity_score: float = Field(default=0.0, index=True)
    view_count: int = Field(default=0)

    is_active: bool = Field(default=True, index=True)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    genres: list["Genre"] = Relationship(
        back_populates="movies",
        link_model=MovieGenre,
    )

    keywords: list["Keyword"] = Relationship(
        back_populates="movies",
        link_model=MovieKeyword,
    )

    cast_members: list["MovieCast"] = Relationship(back_populates="movie")
    director_links: list["MovieDirector"] = Relationship(back_populates="movie")


class MovieCast(SQLModel, table=True):
    __tablename__ = "movie_cast"
    __table_args__ = (
        UniqueConstraint("movie_id", "person_id", name="unique_movie_cast_member"),
    )

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    movie_id: str = Field(foreign_key="movies.id", index=True)
    person_id: str = Field(foreign_key="people.id", index=True)

    character_name: Optional[str] = None
    cast_order: Optional[int] = None

    movie: Optional["Movie"] = Relationship(back_populates="cast_members")
    person: Optional["Person"] = Relationship(back_populates="cast_roles")


class MovieDirector(SQLModel, table=True):
    __tablename__ = "movie_directors"
    __table_args__ = (
        UniqueConstraint("movie_id", "person_id", name="unique_movie_director"),
    )

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    movie_id: str = Field(foreign_key="movies.id", index=True)
    person_id: str = Field(foreign_key="people.id", index=True)

    movie: Optional["Movie"] = Relationship(back_populates="director_links")
    person: Optional["Person"] = Relationship(back_populates="directed_movies")
