from datetime import datetime, timezone
from typing import Optional
import uuid

from sqlmodel import Field, SQLModel, UniqueConstraint


class Watchlist(SQLModel, table=True):
    __tablename__ = "watchlists"
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="unique_user_movie_watchlist"),
    )

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    user_id: str = Field(foreign_key="users.id", index=True)
    movie_id: str = Field(foreign_key="movies.id", index=True)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )