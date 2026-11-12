from fastapi import APIRouter, HTTPException

from src import crud
from src.dependencies import CurrentUser, DbSession
from src.schemas import (
    MessageResponse,
    PostRead,
    SubscriptionRead,
    AccountRead,
    UserUpdate,
    ViewCreate,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=AccountRead)
def me(user: CurrentUser):
    return user


@router.patch("/me", response_model=AccountRead)
def update_me(data: UserUpdate, user: CurrentUser, db: DbSession):
    updated = crud.update_user(db, user.id, **data.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(updated)
    return updated


@router.get("/me/subscriptions", response_model=list[SubscriptionRead])
def my_subscriptions(user: CurrentUser, db: DbSession):
    return crud.list_user_subscriptions(db, user.id)


@router.post(
    "/me/subscriptions/{tag_id}",
    response_model=MessageResponse,
    status_code=201,
)
def subscribe(tag_id: int, user: CurrentUser, db: DbSession):
    if crud.get_tag(db, tag_id) is None:
        raise HTTPException(404, "Tag not found")
    crud.subscribe(db, user.id, tag_id)
    db.commit()
    return MessageResponse(status="ok", detail="subscribed")


@router.delete("/me/subscriptions/{tag_id}", status_code=204)
def unsubscribe(tag_id: int, user: CurrentUser, db: DbSession):
    if not crud.unsubscribe(db, user.id, tag_id):
        raise HTTPException(404, "Subscription not found")
    db.commit()


@router.get("/me/library", response_model=list[PostRead])
def my_library(user: CurrentUser, db: DbSession):
    return crud.list_user_library(db, user.id)


@router.post(
    "/me/library/{post_id}",
    response_model=MessageResponse,
    status_code=201,
)
def add_to_library(post_id: int, user: CurrentUser, db: DbSession):
    if crud.get_post(db, post_id) is None:
        raise HTTPException(404, "Post not found")
    crud.add_to_library(db, user.id, post_id)
    db.commit()
    return MessageResponse(status="ok", detail="added")


@router.delete("/me/library/{post_id}", status_code=204)
def remove_from_library(post_id: int, user: CurrentUser, db: DbSession):
    if not crud.remove_from_library(db, user.id, post_id):
        raise HTTPException(404, "Post is not in library")
    db.commit()


@router.post("/me/views", response_model=MessageResponse, status_code=201)
def record_view(data: ViewCreate, user: CurrentUser, db: DbSession):
    if crud.get_post(db, data.post_id) is None:
        raise HTTPException(404, "Post not found")
    crud.record_view(db, data.post_id, user.id, data.read_seconds)
    db.commit()
    return MessageResponse(status="ok", detail="view recorded")