from pydantic import BaseModel, Field


class KeywordCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class KeywordRead(BaseModel):
    id: str
    name: str