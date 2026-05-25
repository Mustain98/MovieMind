from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserRead,
    Token,
    TokenPayload,
)

from app.schemas.genre import (
    GenreCreate,
    GenreRead,
)

from app.schemas.keyword import (
    KeywordCreate,
    KeywordRead,
)

from app.schemas.person import (
    PersonCreate,
    PersonRead,
)

from app.schemas.movie import (
    CastMemberCreate,
    CastMemberRead,
    MovieCreate,
    MovieCreateWithMetadata,
    MovieUpdate,
    MovieRead,
    MovieDetailRead,
    MovieSearchResult,
    MovieEmbeddingText,
    build_movie_embedding_text,
)

from app.schemas.rating import (
    RatingCreate,
    RatingUpdate,
    RatingRead,
)

from app.schemas.comment import (
    CommentCreate,
    CommentUpdate,
    CommentRead,
)

from app.schemas.watchlist import (
    WatchlistCreate,
    WatchlistRead,
    WatchlistMovieRead,
)

from app.schemas.recommendation import (
    RecommendationItem,
    RecommendationResponse,
    MoodRecommendationRequest,
    SimilarMovieResponse,
    RecommendationHistoryRead,
)


__all__ = [
    "UserCreate",
    "UserLogin",
    "UserRead",
    "Token",
    "TokenPayload",

    "GenreCreate",
    "GenreRead",

    "KeywordCreate",
    "KeywordRead",

    "PersonCreate",
    "PersonRead",

    "CastMemberCreate",
    "CastMemberRead",
    "MovieCreate",
    "MovieCreateWithMetadata",
    "MovieUpdate",
    "MovieRead",
    "MovieDetailRead",
    "MovieSearchResult",
    "MovieEmbeddingText",
    "build_movie_embedding_text",

    "RatingCreate",
    "RatingUpdate",
    "RatingRead",

    "CommentCreate",
    "CommentUpdate",
    "CommentRead",

    "WatchlistCreate",
    "WatchlistRead",
    "WatchlistMovieRead",

    "RecommendationItem",
    "RecommendationResponse",
    "MoodRecommendationRequest",
    "SimilarMovieResponse",
    "RecommendationHistoryRead",
]