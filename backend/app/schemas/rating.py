from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class RatingCreate(BaseModel):
    score: float = Field(ge=1, le=5)


class RatingUpdate(BaseModel):
    score: float = Field(ge=1, le=5)


class RatingRead(BaseModel):
    id: str
    user_id: str
    movie_id: str
    score: float
    created_at: datetime
    updated_at: datetime