from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.movie_genre import MovieGenre
from app.models.movie_keyword import MovieKeyword

if TYPE_CHECKING:
    from app.models.genre import Genre
    from app.models.keyword import Keyword
    from app.models.movie_cast import MovieCast
    from app.models.movie_director import MovieDirector
import uuid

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

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    genres: list["Genre"] = Relationship(
        back_populates="movies",
        link_model=MovieGenre,
    )

    keywords: list["Keyword"] = Relationship(
        back_populates="movies",
        link_model=MovieKeyword,
    )

    cast_members: list["MovieCast"] = Relationship(
        back_populates="movie",
    )

    director_links: list["MovieDirector"] = Relationship(
        back_populates="movie",
    )