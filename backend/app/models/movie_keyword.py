from typing import Optional

from sqlmodel import Field, SQLModel, UniqueConstraint
import uuid

class MovieKeyword(SQLModel, table=True):
    __tablename__ = "movie_keywords"
    __table_args__ = (
        UniqueConstraint("movie_id", "keyword_id", name="unique_movie_keyword"),
    )

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    movie_id: str = Field(foreign_key="movies.id", index=True)
    keyword_id: str = Field(foreign_key="keywords.id", index=True)