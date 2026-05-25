from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel
import uuid

class Comment(SQLModel, table=True):
    __tablename__ = "comments"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))

    user_id: str = Field(foreign_key="users.id", index=True)
    movie_id: str = Field(foreign_key="movies.id", index=True)

    content: str

    is_deleted: bool = Field(default=False, index=True)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )