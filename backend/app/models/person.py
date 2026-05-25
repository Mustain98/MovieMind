from typing import Optional, TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.movie_cast import MovieCast
    from app.models.movie_director import MovieDirector

import uuid 

class Person(SQLModel, table=True):
    __tablename__ = "people"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    name: str = Field(index=True)
    profile_url: Optional[str] = None

    cast_roles: list["MovieCast"] = Relationship(back_populates="person")
    directed_movies: list["MovieDirector"] = Relationship(back_populates="person")