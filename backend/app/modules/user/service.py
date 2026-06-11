from sqlmodel import Session

from app.models import User


def get_user_by_id(session: Session, user_id: str) -> User | None:
    return session.get(User, user_id)
