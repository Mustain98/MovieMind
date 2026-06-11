from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.user.router import router as user_router
from app.modules.movie.router import movie_router, home_router
from app.modules.comment.router import router as comment_router
from app.modules.rating.router import router as rating_router
from app.modules.watchlist.router import router as watchlist_router
from app.modules.recommendation.router import router as recommendation_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(user_router)
api_router.include_router(movie_router)
api_router.include_router(home_router)
api_router.include_router(comment_router)
api_router.include_router(rating_router)
api_router.include_router(watchlist_router)
api_router.include_router(recommendation_router)
