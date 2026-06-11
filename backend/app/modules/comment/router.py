from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import SessionDep, get_current_user
from app.models import User
from app.modules.comment.schemas import CommentCreate, CommentRead
from app.modules.comment.service import create_comment, delete_comment, get_movie_comments


router = APIRouter(prefix="/movies", tags=["Comments"])


@router.post("/{movie_id}/comments", response_model=CommentRead, status_code=201)
def add_comment(
    movie_id: str,
    data: CommentCreate,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return create_comment(movie_id, data, session, current_user)


@router.get("/{movie_id}/comments", response_model=list[CommentRead])
def list_comments(movie_id: str, session: SessionDep):
    return get_movie_comments(movie_id, session)


@router.delete("/comments/{comment_id}")
def remove_comment(
    comment_id: str,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return delete_comment(comment_id, session, current_user)
