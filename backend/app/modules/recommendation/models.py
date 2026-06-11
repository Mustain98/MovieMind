import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from sqlmodel import Field, SQLModel


class Sentiment(str, Enum):
    Positive = "positive"
    Neutral = "neutral"
    Negative = "negative"


class MovieEvent(SQLModel, table=True):
    __tablename__ = "movie_events"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)

    user_id: Optional[str] = Field(default=None, foreign_key="users.id", index=True)
    movie_id: str = Field(foreign_key="movies.id", index=True)

    event_type: str = Field(index=True)

    value: Optional[float] = None
    sentiment: Optional[Sentiment] = Field(default=None, index=True)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True,
    )


class RecommendationHistory(SQLModel, table=True):
    __tablename__ = "recommendation_history"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    user_id: Optional[str] = Field(default=None, foreign_key="users.id", index=True)
    movie_id: str = Field(foreign_key="movies.id", index=True)

    recommendation_type: str = Field(index=True)
    score: Optional[float] = None
    reason: Optional[str] = None

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
