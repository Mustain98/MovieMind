from typing import Optional

from sqlmodel import Field, SQLModel, UniqueConstraint
import uuid

class MovieGenre(SQLModel, table=True):
    __tablename__ = "movie_genres"
    __table_args__ = (
        UniqueConstraint("movie_id", "genre_id", name="unique_movie_genre"),
    )

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    movie_id: str = Field(foreign_key="movies.id", index=True)
    genre_id: str = Field(foreign_key="genres.id", index=True)