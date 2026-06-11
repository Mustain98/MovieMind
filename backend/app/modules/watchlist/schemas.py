from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class WatchlistCreate(BaseModel):
    movie_id: str


class WatchlistRead(BaseModel):
    id: str
    user_id: str
    movie_id: str
    created_at: datetime


class WatchlistMovieRead(BaseModel):
    watchlist_id: str
    movie_id: str

    title: str
    overview: str

    release_year: Optional[int] = None
    poster_url: Optional[str] = None

    average_rating: float
    rating_count: int

    created_at: datetime
