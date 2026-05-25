from datetime import datetime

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

    release_year: int | None = None
    poster_url: str | None = None

    average_rating: float
    rating_count: int

    created_at: datetime