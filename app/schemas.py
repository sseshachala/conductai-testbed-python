from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


# Comment schemas
class CommentBase(BaseModel):
    body: str
    author: Optional[str] = None


class CommentCreate(CommentBase):
    pass


class CommentResponse(CommentBase):
    id: int
    post_id: int
    created_at: datetime
    author_display: str = ""

    model_config = {"from_attributes": True}


# Post schemas
class PostBase(BaseModel):
    title: str
    body: str
    author: str


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None
    author: Optional[str] = None


class PostResponse(PostBase):
    id: int
    created_at: datetime
    updated_at: datetime
    comments: List[CommentResponse] = []

    model_config = {"from_attributes": True}


class PostSummary(PostBase):
    id: int
    created_at: datetime
    comment_count: int = 0

    model_config = {"from_attributes": True}
