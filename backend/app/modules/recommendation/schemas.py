from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RecommendationItem(BaseModel):
    movie_id: str
    title: str
    overview: str

    genres: list[str] = []

    poster_url: Optional[str] = None
    release_year: Optional[int] = None

    average_rating: float = 0.0
    rating_count: int = 0

    score: Optional[float] = None
    reason: Optional[str] = None


class RecommendationResponse(BaseModel):
    recommendation_type: str
    user_type: str
    items: list[RecommendationItem]


class MoodRecommendationRequest(BaseModel):
    mood: str = Field(min_length=1, max_length=100)


class SimilarMovieResponse(BaseModel):
    source_movie_id: str
    source_title: str
    items: list[RecommendationItem]


class RecommendationHistoryRead(BaseModel):
    id: str
    user_id: Optional[str] = None
    movie_id: str
    recommendation_type: str
    score: Optional[float] = None
    reason: Optional[str] = None
    created_at: datetime
