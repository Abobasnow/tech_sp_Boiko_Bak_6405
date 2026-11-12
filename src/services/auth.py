from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src import crud, models
from src.config import ACCESS_TOKEN_EXPIRE_MINUTES
from src.schemas import AccountCreate
from src.security import create_access_token, hash_password, verify_password


def register_account(
    db: Session, data: AccountCreate, *, force_role: str = "user"
) -> tuple[models.Account, str]:
    if crud.get_account_by_email(db, data.email) is not None:
        raise HTTPException(status_code=409, detail="Email already registered")

    account = crud.create_account(
        db,
        email=data.email,
        username=data.username,
        password=hash_password(data.password),
    )
    nickname = data.nickname or data.username

    if force_role == "admin":
        crud.create_admin(db, account_id=account.id, name=nickname)
    else:
        crud.create_user(db, account_id=account.id, nickname=nickname)

    db.commit()
    db.refresh(account)

    token = create_access_token(
        subject=account.id, username=account.username, role=force_role
    )
    return account, token


def authenticate(db: Session, email: str, password: str) -> tuple[str, int]:
    account = crud.get_account_by_email(db, email)
    if account is None or not verify_password(password, account.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    role = "admin" if account.admin is not None else "user"
    token = create_access_token(
        subject=account.id, username=account.username, role=role
    )
    return token, ACCESS_TOKEN_EXPIRE_MINUTES * 60