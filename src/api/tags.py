from fastapi import APIRouter, HTTPException

from src import crud
from src.dependencies import CurrentAdmin, DbSession
from src.schemas import TagCreate, TagRead, TagUpdate

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("", response_model=list[TagRead])
def list_tags(db: DbSession):
    return crud.list_tags(db)


@router.get("/{tag_id}", response_model=TagRead)
def get_tag(tag_id: int, db: DbSession):
    tag = crud.get_tag(db, tag_id)
    if tag is None:
        raise HTTPException(404, "Tag not found")
    return tag


@router.post("", response_model=TagRead, status_code=201)
def create_tag(data: TagCreate, admin: CurrentAdmin, db: DbSession):
    if crud.get_tag_by_name(db, data.name):
        raise HTTPException(409, "Tag with this name already exists")
    tag = crud.create_tag(db, name=data.name, description=data.description)
    db.commit()
    db.refresh(tag)
    return tag


@router.patch("/{tag_id}", response_model=TagRead)
def update_tag(tag_id: int, data: TagUpdate, admin: CurrentAdmin, db: DbSession):
    tag = crud.update_tag(db, tag_id, **data.model_dump(exclude_unset=True))
    if tag is None:
        raise HTTPException(404, "Tag not found")
    db.commit()
    db.refresh(tag)
    return tag


@router.delete("/{tag_id}", status_code=204)
def delete_tag(tag_id: int, admin: CurrentAdmin, db: DbSession):
    if not crud.delete_tag(db, tag_id):
        raise HTTPException(404, "Tag not found")
    db.commit()