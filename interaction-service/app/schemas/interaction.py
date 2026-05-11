from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class CommentModerate(BaseModel):
    is_hidden: bool


class CommentRead(BaseModel):
    id: int
    video_id: int
    user_id: int
    username: str
    text: str
    is_hidden: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LikeStatus(BaseModel):
    video_id: int
    likes_count: int
    liked_by_me: bool


class Message(BaseModel):
    detail: str
