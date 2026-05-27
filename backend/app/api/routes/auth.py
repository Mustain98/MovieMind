from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.security import (
    create_access_token,
    get_password_hash,
    verify_password,
)
from app.core.database import get_session
from app.models import User
from app.schemas import Token, UserCreate, UserLogin, UserRead


router = APIRouter(prefix="/auth", tags=["Auth"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(data: UserCreate, session: SessionDep):
    existing_username = session.exec(
        select(User).where(User.username == data.username)
    ).first()

    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )

    existing_email = session.exec(
        select(User).where(User.email == data.email)
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists",
        )

    user = User(
        username=data.username,
        email=data.email,
        password=get_password_hash(data.password),
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    return user


@router.post("/login", response_model=Token)
def login_user(data: UserLogin, session: SessionDep):
    user = session.exec(
        select(User).where(
            (User.username == data.username_or_email)
            | (User.email == data.username_or_email)
        )
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username/email or password",
        )

    if not verify_password(data.password, user.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid username/email or password",
        )

    access_token = create_access_token(
        subject=user.id,
        additional_claims={
            "is_superuser": user.is_superuser,
        },
    )

    return Token(access_token=access_token, token_type="bearer")
