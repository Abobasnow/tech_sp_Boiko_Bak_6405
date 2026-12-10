from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from src.rabbitmq import publish_new_post_event

from src import crud
from src.dependencies import CurrentAdmin, CurrentUser, DbSession
from src.schemas import PostCreate, PostRead, PostUpdate
from src.services import posts as post_service

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("", response_model=list[PostRead])
def list_posts(
    db: DbSession,
    tag_id: int | None = None,
    q: str | None = Query(default=None, description="Поиск по title/body"),
):
    if q:
        return crud.search_posts(db, q)
    if tag_id is not None:
        return crud.list_posts_by_tag(db, tag_id)
    return crud.list_published_posts(db)


@router.get("/{post_id}", response_model=PostRead)
def get_post(post_id: int, db: DbSession):
    post = crud.get_post(db, post_id)
    if post is None or not post.is_published:
        raise HTTPException(404, "Post not found")
    return post


@router.post("", response_model=PostRead, status_code=201)
async def create_post(
        data: PostCreate,
        admin: CurrentAdmin,
        db: DbSession,
):
    post = post_service.create_post_for_admin(db, admin, data)

    tag_name = post.tag.name if post.tag else "Без тега"

    await publish_new_post_event(post.title, tag_name)

    return post


@router.patch("/{post_id}", response_model=PostRead)
def update_post(post_id: int, data: PostUpdate, admin: CurrentAdmin, db: DbSession):
    return post_service.update_post_safe(db, post_id, data)


@router.delete("/{post_id}", status_code=204)
def delete_post(post_id: int, admin: CurrentAdmin, db: DbSession):
    post_service.delete(db, post_id)


@router.post("/{post_id}/publish", response_model=PostRead)
def publish_post(post_id: int, admin: CurrentAdmin, db: DbSession):
    return post_service.publish(db, post_id)


@router.post("/{post_id}/unpublish", response_model=PostRead)
def unpublish_post(post_id: int, admin: CurrentAdmin, db: DbSession):
    return post_service.unpublish(db, post_id)


@router.get("/recommendations/me", response_model=list[PostRead])
def my_recommendations(user: CurrentUser, db: DbSession, limit: int = 10):
    return crud.recommend_posts_for_user(db, user.id, limit=limit)