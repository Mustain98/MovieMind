from typing import Optional

from pydantic import BaseModel, Field


class PersonCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    profile_url: Optional[str] = None


class PersonRead(BaseModel):
    id: str
    name: str
    profile_url: Optional[str] = None