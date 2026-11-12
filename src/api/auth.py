from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from src.dependencies import DbSession
from src.schemas import AccountCreate, Token
from src.services import auth as auth_service

router = APIRouter(tags=["auth"])


@router.post("/register", response_model=Token, status_code=201)
def register(data: AccountCreate, db: DbSession):
    _, token = auth_service.register_account(db, data, force_role="user")
    return Token(access_token=token)


@router.post("/login", response_model=Token)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DbSession,
):
    token, expires_in = auth_service.authenticate(
        db, email=form.username, password=form.password
    )
    return Token(access_token=token, expires_in=expires_in)