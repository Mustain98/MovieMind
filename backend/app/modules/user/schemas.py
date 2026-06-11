from pydantic import BaseModel, EmailStr


class UserRead(BaseModel):
    id: str
    username: str
    email: EmailStr
    is_active: bool
    is_superuser: bool
