from fastapi import HTTPException, status
from sqlmodel import Session

from app.models import Movie, User
from app.services.event_sentiment_service import log_rating_event
from app.modules.movie.service import get_movie_with_relations


def rate_movie(movie_id: str, rating: int, session: Session, user: User) -> dict:
    if rating < 1 or rating > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rating must be between 1 and 5",
        )

    movie = get_movie_with_relations(session, movie_id)

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    movie.average_rating = (
        (movie.average_rating * movie.rating_count + rating)
        / (movie.rating_count + 1)
    )
    movie.rating_count += 1
    movie.popularity_score = movie.view_count * 1 + movie.rating_count * 2

    session.add(movie)
    log_rating_event(session, movie.id, user.id, rating)
    session.commit()
    session.refresh(movie)

    return {
        "message": "Movie rated successfully",
        "movie_id": movie.id,
        "average_rating": movie.average_rating,
        "rating_count": movie.rating_count,
    }
