from typing import Optional, TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel, UniqueConstraint

if TYPE_CHECKING:
    from app.models.movie import Movie
    from app.models.person import Person
import uuid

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