from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.user_role import UserRole


class OwnerResponse(BaseModel):
    id: int
    email: str
    username: str
    model_config = {"from_attributes": True}


class Post(BaseModel):
    id: int
    owner: Optional[OwnerResponse] = None
    title: str
    content: str
    published: bool = True
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


class PostCreate(BaseModel):
    title: str
    content: str


class PostUpdate(BaseModel):
    title: str
    content: str


class PostPatch(BaseModel):
    title: str | None = None
    content: str | None = None


class PostWithoutOwner(BaseModel):
    id: int
    title: str
    content: str
    published: bool = True
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


class PostResponse(Post):
    pass


class LikedUser(BaseModel):
    id: int
    username: str
    email: str


class PostOwner(BaseModel):
    username: str
    email: str


class PostWithVotedNonVotedUser(BaseModel):
    id: int
    title: str
    content: str
    owner: PostOwner
    likes: int
    liked_by: list[LikedUser]
    model_config = {"from_attributes": True}


class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: int
    role: UserRole


class VoteCreate(BaseModel):
    post_id: int
    dir: int  # action from frontend 1 = like and 0 is not like
