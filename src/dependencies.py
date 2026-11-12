from typing import Annotated, Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from src import crud, models
from src.db import SessionLocal
from src.security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

DbSession = Annotated[Session, Depends(get_db)]

def _unauthorized(detail: str = "Could not validate credentials") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )

def get_current_account(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: DbSession,
) -> models.Account:
    payload = decode_token(token)
    if payload is None or "sub" not in payload:
        raise _unauthorized("Invalid or expired token")
    try:
        account_id = int(payload["sub"])
    except (TypeError, ValueError):
        raise _unauthorized("Invalid token subject")
    account = crud.get_account(db, account_id)
    if account is None:
        raise _unauthorized("Account not found")
    return account

CurrentAccount = Annotated[models.Account, Depends(get_current_account)]

def get_current_user(account: CurrentAccount, db: DbSession) -> models.User:
    user = account.user
    if user is None:
        user = db.query(models.User).filter(models.User.account_id == account.id).first()
    if user is None:
        raise HTTPException(status_code=403, detail="Account has no user profile")
    return user

def get_current_admin(account: CurrentAccount, db: DbSession) -> models.Admin:
    admin = account.admin
    if admin is None:
        admin = db.query(models.Admin).filter(models.Admin.account_id == account.id).first()
    if admin is None:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return admin

CurrentUser = Annotated[models.User, Depends(get_current_user)]
CurrentAdmin = Annotated[models.Admin, Depends(get_current_admin)]