from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlmodel import Field, SQLModel
import uuid

class RecommendationHistory(SQLModel, table=True):
    __tablename__ = "recommendation_history"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    user_id: Optional[str] = Field(default=None, foreign_key="users.id", index=True)
    movie_id: str = Field(foreign_key="movies.id", index=True)

    recommendation_type: str = Field(index=True)
    score: Optional[float] = None
    reason: Optional[str] = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )