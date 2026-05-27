from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.models import (
    Comment,
    Movie,
    User,
    Watchlist,
)
from app.schemas.comment import CommentCreate
from app.schemas.movie import MovieCreateWithMetadata
from app.services.embedding_service import (
    get_movie_vector,
    search_movies_by_text,
    search_similar_movies_by_vector,
)
from app.services.movie_service import (
    create_movie_with_metadata,
    get_movie_with_relations,
    serialize_movie_detail,
)
from app.services.event_sentiment_service import (
    log_comment_event,
    log_movie_view_event,
    log_rating_event,
    log_watchlist_add_event,
)

def create_movie_controller(data:MovieCreateWithMetadata,session:Session,user:User):
    if not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can create movies",
        )

    movie = create_movie_with_metadata(session, data)

    return serialize_movie_detail(movie)

def get_movies_controller(skip:int,limit:int,session:Session):
    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .offset(skip)
        .limit(limit)
    )

    movies = session.exec(statement).all()

    return movies

def search_movies_controller(query:str,session:Session,limit:int):
    results = search_movies_by_text(query=query, limit=limit)

    movie_ids = [result.payload["movie_id"] for result in results]

    if not movie_ids:
        return []

    statement = select(Movie).where(Movie.id.in_(movie_ids))
    movies = session.exec(statement).all()

    movie_map = {movie.id: movie for movie in movies}

    response = []

    for result in results:
        movie_id = result.payload["movie_id"]
        movie = movie_map.get(movie_id)

        if movie:
            response.append(
                {
                    "id": movie.id,
                    "title": movie.title,
                    "overview": movie.overview,
                    "release_year": movie.release_year,
                    "poster_url": movie.poster_url,
                    "average_rating": movie.average_rating,
                    "rating_count": movie.rating_count,
                    "score": result.score,
                    "genres": result.payload.get("genres", []),
                }
            )

    return response

def get_movie_detail_controller(
    movie_id: str,
    session: Session,
    user: User | None = None,
):
    movie = get_movie_with_relations(session, movie_id)

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    movie.view_count += 1

    movie.popularity_score = (
        movie.view_count * 1
        + movie.rating_count * 2
    )

    session.add(movie)
    log_movie_view_event(session, movie.id, user.id if user else None)
    session.commit()
    session.refresh(movie)

    movie = get_movie_with_relations(session, movie_id)
    return serialize_movie_detail(movie)

def get_similar_movies_controller(movie_id:str,session:Session,limit:int):
    source_movie = session.get(Movie, movie_id)

    if not source_movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    vector = get_movie_vector(movie_id)

    if vector is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie embedding not found",
        )

    results = search_similar_movies_by_vector(
        vector=vector,
        limit=limit + 1,
    )

    filtered_results = [
        result for result in results
        if result.payload.get("movie_id") != movie_id
    ][:limit]

    movie_ids = [
        result.payload["movie_id"]
        for result in filtered_results
    ]

    if not movie_ids:
        return {
            "source_movie_id": movie_id,
            "source_title": source_movie.title,
            "items": [],
        }

    statement = select(Movie).where(Movie.id.in_(movie_ids))
    movies = session.exec(statement).all()

    movie_map = {movie.id: movie for movie in movies}

    items = []

    for result in filtered_results:
        similar_movie_id = result.payload["movie_id"]
        movie = movie_map.get(similar_movie_id)

        if movie:
            items.append(
                {
                    "movie_id": movie.id,
                    "title": movie.title,
                    "overview": movie.overview,
                    "poster_url": movie.poster_url,
                    "release_year": movie.release_year,
                    "average_rating": movie.average_rating,
                    "rating_count": movie.rating_count,
                    "genres": result.payload.get("genres", []),
                    "score": result.score,
                    "reason": f"Similar to {source_movie.title}",
                }
            )

    return {
        "source_movie_id": movie_id,
        "source_title": source_movie.title,
        "items": items,
    }

def rate_movie_controller(movie_id: str, rating: int, session: Session, user: User):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login required to rate",
        )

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

    movie.popularity_score = (
        movie.view_count * 1
        + movie.rating_count * 2
    )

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

def add_to_watchlist_controller(movie_id: str, session: Session, user: User):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login required to add movie to watchlist",
        )

    movie = get_movie_with_relations(session, movie_id)

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    existing_watchlist = session.exec(
        select(Watchlist).where(
            Watchlist.user_id == user.id,
            Watchlist.movie_id == movie_id,
        )
    ).first()

    if existing_watchlist:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Movie already exists in watchlist",
        )

    watchlist = Watchlist(
        user_id=user.id,
        movie_id=movie.id,
    )

    session.add(watchlist)

    movie.popularity_score = (
        movie.view_count * 1
        + movie.rating_count * 2
        + 3
    )
    session.add(movie)
    log_watchlist_add_event(session, movie.id, user.id)

    session.commit()
    session.refresh(watchlist)

    return watchlist

def get_movies_from_watchlist(session: Session, user: User):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login required to view watchlist",
        )

    watchlist_items = session.exec(
        select(Watchlist).where(Watchlist.user_id == user.id)
    ).all()

    if not watchlist_items:
        return []

    movie_ids = [item.movie_id for item in watchlist_items]

    movies = session.exec(
        select(Movie).where(Movie.id.in_(movie_ids))
    ).all()

    movie_map = {movie.id: movie for movie in movies}

    response = []

    for item in watchlist_items:
        movie = movie_map.get(item.movie_id)

        if movie:
            response.append(
                {
                    "watchlist_id": item.id,
                    "movie_id": movie.id,
                    "title": movie.title,
                    "overview": movie.overview,
                    "release_year": movie.release_year,
                    "poster_url": movie.poster_url,
                    "average_rating": movie.average_rating,
                    "rating_count": movie.rating_count,
                    "created_at": item.created_at,
                }
            )

    return response

def remove_from_watchlist_controller(movie_id: str, session: Session, user: User):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login required to remove movie from watchlist",
        )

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

    return {
        "message": "Movie removed from watchlist",
        "movie_id": movie_id,
    }

def create_comment_controller(
    movie_id: str,
    data: CommentCreate,
    session: Session,
    user: User,
):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login required to comment",
        )

    movie = session.get(Movie, movie_id)

    if not movie or not movie.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    comment = Comment(
        user_id=user.id,
        movie_id=movie.id,
        content=data.content,
    )

    session.add(comment)
    log_comment_event(session, movie.id, user.id, data.content)
    session.commit()
    session.refresh(comment)

    return comment

def get_movie_comments_controller(movie_id: str, session: Session):
    movie = session.get(Movie, movie_id)

    if not movie or not movie.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )

    statement = (
        select(Comment)
        .where(Comment.movie_id == movie_id)
        .where(Comment.is_deleted == False)
        .order_by(Comment.created_at.desc())
    )

    return session.exec(statement).all()

def delete_comment_controller(comment_id: str, session: Session, user: User):
    if not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can delete comments",
        )

    comment = session.get(Comment, comment_id)

    if not comment or comment.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )

    comment.is_deleted = True
    comment.updated_at = datetime.now(timezone.utc)

    session.add(comment)
    session.commit()

    return {
        "message": "Comment deleted successfully",
        "comment_id": comment_id,
    }
