from typing import Optional, TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.movie_genre import MovieGenre

if TYPE_CHECKING:
    from app.models.movie import Movie

import uuid

class Genre(SQLModel, table=True):
    __tablename__ = "genres"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(index=True, unique=True)

    movies: list["Movie"] = Relationship(
        back_populates="genres",
        link_model=MovieGenre,
    )