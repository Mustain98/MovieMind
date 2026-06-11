from fastapi import APIRouter

from app.api.deps import SessionDep
from app.modules.auth.schemas import Token, UserCreate, UserLogin
from app.modules.auth.service import login_user, register_user
from app.modules.user.schemas import UserRead


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(data: UserCreate, session: SessionDep):
    return register_user(data, session)


@router.post("/login", response_model=Token)
def login(data: UserLogin, session: SessionDep):
    return login_user(data, session)
