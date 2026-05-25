from sqlmodel import SQLModel,Field
from datetime import datetime,timezone
import uuid
from typing import Optional
from pydantic import EmailStr

class User(SQLModel,table=True):
    __tablename__="users"

    id: str = Field(primary_key=True, default_factory=lambda: str(uuid.uuid4()))
    username:str=Field(unique=True)
    email:EmailStr=Field(unique=True)
    password:str=Field(nullable=False)
    is_active:bool=Field(default=True)
    is_superuser:bool=Field(default=False)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )