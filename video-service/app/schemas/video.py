from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)


class CategoryRead(BaseModel):
    id: int
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VideoCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(default="", max_length=3000)
    category_id: int | None = None


class VideoRead(BaseModel):
    id: int
    title: str
    description: str
    filename: str | None
    video_object_name: str | None
    cover_object_name: str | None
    video_url: str | None = None
    cover_url: str | None = None
    owner_id: int
    category_id: int | None
    category: CategoryRead | None = None
    views_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Message(BaseModel):
    detail: str
