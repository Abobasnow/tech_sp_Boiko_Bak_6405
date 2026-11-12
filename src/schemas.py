from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class AccountCreate(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)
    nickname: str | None = Field(default=None, max_length=150)


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    username: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 0



class UserBase(BaseModel):
    nickname: str = Field(min_length=1, max_length=150)
    avatar_url: str | None = None
    description: str | None = None


class UserRead(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    created_at: datetime


class UserUpdate(BaseModel):
    nickname: str | None = Field(default=None, min_length=1, max_length=150)
    avatar_url: str | None = None
    description: str | None = None



class AdminRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    can_create_admins: bool
    account_id: int



class TagBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    description: str | None = None


class TagCreate(TagBase):
    pass


class TagUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = None


class TagRead(TagBase):
    model_config = ConfigDict(from_attributes=True)
    id: int



class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    body: str
    summary: str | None = None
    cover_url: str | None = None
    tag_id: int | None = None


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    body: str | None = None
    summary: str | None = None
    cover_url: str | None = None
    tag_id: int | None = None


class PostRead(PostBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    author_id: int | None
    admin_id: int | None
    is_published: bool
    status: str
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime


class SubscriptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    tag_id: int
    created_at: datetime


class ViewCreate(BaseModel):
    post_id: int
    read_seconds: int = 0


class MessageResponse(BaseModel):
    status: str
    detail: str | None = None