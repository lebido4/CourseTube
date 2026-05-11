from uuid import uuid4

from fastapi import HTTPException, UploadFile
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.video import Category, Video, View
from app.schemas.video import CategoryCreate, VideoCreate
from app.services.storage_service import delete_object, public_presigned_url, upload_bytes


ALLOWED_COVER_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_COVER_TYPES = {"image/jpeg", "image/png", "image/webp"}


def serialize_video(video: Video) -> dict:
    return {
        "id": video.id,
        "title": video.title,
        "description": video.description,
        "filename": video.filename,
        "video_object_name": video.video_object_name,
        "cover_object_name": video.cover_object_name,
        "video_url": public_presigned_url(
            settings.minio_video_bucket,
            video.video_object_name,
        ),
        "cover_url": public_presigned_url(
            settings.minio_cover_bucket,
            video.cover_object_name,
        ),
        "owner_id": video.owner_id,
        "category_id": video.category_id,
        "category": video.category,
        "views_count": video.views_count,
        "created_at": video.created_at,
    }


def list_videos(
    db: Session,
    search: str | None = None,
    category_id: int | None = None,
    owner_id: int | None = None,
) -> list[Video]:
    query = db.query(Video)
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(Video.title.ilike(pattern), Video.description.ilike(pattern)))
    if category_id:
        query = query.filter(Video.category_id == category_id)
    if owner_id:
        query = query.filter(Video.owner_id == owner_id)
    return query.order_by(Video.created_at.desc()).all()


def get_video_or_404(db: Session, video_id: int) -> Video:
    video = db.get(Video, video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


def create_video(db: Session, payload: VideoCreate, owner_id: int) -> Video:
    if payload.category_id is not None and db.get(Category, payload.category_id) is None:
        raise HTTPException(status_code=404, detail="Category not found")
    video = Video(
        title=payload.title,
        description=payload.description,
        category_id=payload.category_id,
        owner_id=owner_id,
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    return video


def _extension(filename: str) -> str:
    dot_index = filename.rfind(".")
    return filename[dot_index:].lower() if dot_index >= 0 else ""


def validate_video_file(file: UploadFile, data: bytes) -> None:
    if not file.filename or _extension(file.filename) != ".mp4":
        raise HTTPException(status_code=400, detail="Only .mp4 video files are allowed")
    if len(data) > settings.max_video_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Video file is larger than {settings.max_video_size_mb} MB",
        )


def validate_cover_file(file: UploadFile, data: bytes) -> str:
    extension = _extension(file.filename or "")
    if extension not in ALLOWED_COVER_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Cover must be .jpg, .jpeg, .png or .webp",
        )
    if file.content_type not in ALLOWED_COVER_TYPES:
        raise HTTPException(status_code=400, detail="Invalid cover content type")
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Cover file is larger than 10 MB")
    return extension


def attach_video_file(db: Session, video: Video, file: UploadFile, data: bytes) -> Video:
    validate_video_file(file, data)
    old_object_name = video.video_object_name
    object_name = f"{video.owner_id}/{video.id}/{uuid4()}.mp4"
    upload_bytes(settings.minio_video_bucket, object_name, data, "video/mp4")
    video.filename = file.filename
    video.video_object_name = object_name
    db.commit()
    db.refresh(video)
    delete_object(settings.minio_video_bucket, old_object_name)
    return video


def attach_cover_file(db: Session, video: Video, file: UploadFile, data: bytes) -> Video:
    extension = validate_cover_file(file, data)
    old_object_name = video.cover_object_name
    object_name = f"{video.owner_id}/{video.id}/cover-{uuid4()}{extension}"
    upload_bytes(settings.minio_cover_bucket, object_name, data, file.content_type or "image/jpeg")
    video.cover_object_name = object_name
    db.commit()
    db.refresh(video)
    delete_object(settings.minio_cover_bucket, old_object_name)
    return video


def delete_video(db: Session, video: Video) -> None:
    delete_object(settings.minio_video_bucket, video.video_object_name)
    delete_object(settings.minio_cover_bucket, video.cover_object_name)
    db.delete(video)
    db.commit()


def record_view(db: Session, video: Video, user_id: int | None) -> Video:
    video.views_count += 1
    db.add(View(video_id=video.id, user_id=user_id))
    db.commit()
    db.refresh(video)
    return video


def list_categories(db: Session) -> list[Category]:
    return db.query(Category).order_by(Category.name.asc()).all()


def create_category(db: Session, payload: CategoryCreate) -> Category:
    existing = db.query(Category).filter(Category.name.ilike(payload.name)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")
    category = Category(name=payload.name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def seed_default_categories(db: Session) -> None:
    for name in ["Programming", "Design", "Business", "Education", "Other"]:
        exists = db.query(Category).filter(Category.name == name).first()
        if not exists:
            db.add(Category(name=name))
    db.commit()
