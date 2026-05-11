from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.security import CurrentUser, ensure_owner_or_admin, get_current_user, get_optional_user
from app.database.session import get_db
from app.schemas.video import Message, VideoCreate, VideoRead
from app.services import video_service


router = APIRouter(prefix="/videos", tags=["videos"])


@router.get("", response_model=list[VideoRead])
def get_videos(
    search: str | None = Query(default=None, min_length=1),
    category_id: int | None = None,
    owner_id: int | None = None,
    db: Session = Depends(get_db),
):
    videos = video_service.list_videos(db, search=search, category_id=category_id, owner_id=owner_id)
    return [video_service.serialize_video(video) for video in videos]


@router.get("/search", response_model=list[VideoRead])
def search_videos(
    q: str = Query(min_length=1),
    db: Session = Depends(get_db),
):
    videos = video_service.list_videos(db, search=q)
    return [video_service.serialize_video(video) for video in videos]


@router.post("", response_model=VideoRead, status_code=status.HTTP_201_CREATED)
def create_video(
    payload: VideoCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    video = video_service.create_video(db, payload, owner_id=current_user.id)
    return video_service.serialize_video(video)


@router.get("/{video_id}", response_model=VideoRead)
def get_video(
    video_id: int,
    current_user: CurrentUser | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    video = video_service.get_video_or_404(db, video_id)
    video = video_service.record_view(db, video, user_id=current_user.id if current_user else None)
    return video_service.serialize_video(video)


@router.post("/{video_id}/upload", response_model=VideoRead)
async def upload_video_file(
    video_id: int,
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    video = video_service.get_video_or_404(db, video_id)
    ensure_owner_or_admin(video.owner_id, current_user)
    data = await file.read()
    video = video_service.attach_video_file(db, video, file, data)
    return video_service.serialize_video(video)


@router.post("/{video_id}/cover", response_model=VideoRead)
async def upload_cover_file(
    video_id: int,
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    video = video_service.get_video_or_404(db, video_id)
    ensure_owner_or_admin(video.owner_id, current_user)
    data = await file.read()
    video = video_service.attach_cover_file(db, video, file, data)
    return video_service.serialize_video(video)


@router.delete("/{video_id}", response_model=Message)
def delete_video(
    video_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    video = video_service.get_video_or_404(db, video_id)
    ensure_owner_or_admin(video.owner_id, current_user)
    video_service.delete_video(db, video)
    return {"detail": "Video deleted"}
