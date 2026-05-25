from datetime import datetime, timezone
from typing import Optional
import uuid

from sqlmodel import Field, SQLModel, UniqueConstraint


class Rating(SQLModel, table=True):
    __tablename__ = "ratings"
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="unique_user_movie_rating"),
    )

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    user_id: str = Field(foreign_key="users.id", index=True)
    movie_id: str = Field(foreign_key="movies.id", index=True)

    score: float = Field(ge=1, le=5)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )