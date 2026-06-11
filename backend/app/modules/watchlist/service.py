from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.models import Movie, User, Watchlist
from app.services.event_sentiment_service import log_watchlist_add_event
from app.modules.movie.service import get_movie_with_relations


def add_to_watchlist(movie_id: str, session: Session, user: User) -> Watchlist:
    movie = get_movie_with_relations(session, movie_id)

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    existing = session.exec(
        select(Watchlist).where(
            Watchlist.user_id == user.id,
            Watchlist.movie_id == movie_id,
        )
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Movie already exists in watchlist",
        )

    watchlist = Watchlist(user_id=user.id, movie_id=movie.id)
    session.add(watchlist)

    movie.popularity_score = movie.view_count * 1 + movie.rating_count * 2 + 3
    session.add(movie)
    log_watchlist_add_event(session, movie.id, user.id)

    session.commit()
    session.refresh(watchlist)

    return watchlist


def get_user_watchlist(session: Session, user: User) -> list[dict]:
    watchlist_items = session.exec(
        select(Watchlist).where(Watchlist.user_id == user.id)
    ).all()

    if not watchlist_items:
        return []

    movie_ids = [item.movie_id for item in watchlist_items]
    movies = session.exec(select(Movie).where(Movie.id.in_(movie_ids))).all()
    movie_map = {movie.id: movie for movie in movies}

    response = []
    for item in watchlist_items:
        movie = movie_map.get(item.movie_id)
        if movie:
            response.append({
                "watchlist_id": item.id,
                "movie_id": movie.id,
                "title": movie.title,
                "overview": movie.overview,
                "release_year": movie.release_year,
                "poster_url": movie.poster_url,
                "average_rating": movie.average_rating,
                "rating_count": movie.rating_count,
                "created_at": item.created_at,
            })

    return response


def remove_from_watchlist(movie_id: str, session: Session, user: User) -> dict:
    watchlist_item = session.exec(
        select(Watchlist).where(
            Watchlist.user_id == user.id,
            Watchlist.movie_id == movie_id,
        )
    ).first()

    if not watchlist_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found in watchlist",
        )

    session.delete(watchlist_item)
    session.commit()

    return {"message": "Movie removed from watchlist", "movie_id": movie_id}
