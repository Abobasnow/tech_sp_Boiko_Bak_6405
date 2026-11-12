from fastapi import HTTPException
from sqlalchemy.orm import Session

from src import crud, models
from src.schemas import PostCreate, PostUpdate


def create_post_for_admin(
    db: Session, admin: models.Admin, data: PostCreate
) -> models.Post:
    if data.tag_id is not None and crud.get_tag(db, data.tag_id) is None:
        raise HTTPException(404, "Tag not found")
    post = crud.create_post(
        db,
        title=data.title,
        body=data.body,
        summary=data.summary,
        cover_url=data.cover_url,
        tag_id=data.tag_id,
        admin_id=admin.id,
    )
    db.commit()
    db.refresh(post)
    return post


def update_post_safe(db: Session, post_id: int, data: PostUpdate) -> models.Post:
    post = crud.get_post(db, post_id)
    if post is None:
        raise HTTPException(404, "Post not found")
    patch = data.model_dump(exclude_unset=True)
    if "tag_id" in patch and patch["tag_id"] is not None:
        if crud.get_tag(db, patch["tag_id"]) is None:
            raise HTTPException(404, "Tag not found")
    updated = crud.update_post(db, post_id, **patch)
    db.commit()
    db.refresh(updated)
    return updated


def publish(db: Session, post_id: int) -> models.Post:
    post = crud.publish_post(db, post_id)
    if post is None:
        raise HTTPException(404, "Post not found")
    db.commit()
    db.refresh(post)
    return post


def unpublish(db: Session, post_id: int) -> models.Post:
    post = crud.unpublish_post(db, post_id)
    if post is None:
        raise HTTPException(404, "Post not found")
    db.commit()
    db.refresh(post)
    return post


def delete(db: Session, post_id: int) -> None:
    if not crud.delete_post(db, post_id):
        raise HTTPException(404, "Post not found")
    db.commit()