from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.models import Comment, Movie
from app.modules.comment.schemas import CommentCreate
from app.models import User
from app.services.event_sentiment_service import log_comment_event


def create_comment(movie_id: str, data: CommentCreate, session: Session, user: User) -> Comment:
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


def get_movie_comments(movie_id: str, session: Session) -> list[Comment]:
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


def delete_comment(comment_id: str, session: Session, user: User) -> dict:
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

    return {"message": "Comment deleted successfully", "comment_id": comment_id}
