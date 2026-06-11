from app.modules.user.model import User

from app.modules.movie.models import (
    Movie,
    Genre,
    Keyword,
    Person,
    MovieGenre,
    MovieKeyword,
    MovieCast,
    MovieDirector,
)

from app.modules.comment.model import Comment
from app.modules.rating.model import Rating
from app.modules.watchlist.model import Watchlist
from app.modules.recommendation.models import RecommendationHistory, MovieEvent, Sentiment


__all__ = [
    "User",
    "Movie",
    "Genre",
    "Keyword",
    "Person",
    "MovieGenre",
    "MovieKeyword",
    "MovieCast",
    "MovieDirector",
    "Rating",
    "Comment",
    "Watchlist",
    "RecommendationHistory",
    "MovieEvent",
    "Sentiment",
]