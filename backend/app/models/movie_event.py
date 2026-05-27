from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4

from sqlmodel import Field, SQLModel


class Sentiment(str, Enum):
    Positive = "positive"
    Neutral = "neutral"
    Negative = "negative"


class MovieEvent(SQLModel, table=True):
    __tablename__ = "movie_events"

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)

    user_id: Optional[str] = Field(default=None, foreign_key="users.id", index=True)
    movie_id: str = Field(foreign_key="movies.id", index=True)

    event_type: str = Field(index=True)

    value: Optional[float] = None
    sentiment: Optional[Sentiment] = Field(default=None, index=True)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True,
    )