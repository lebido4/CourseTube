from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import CurrentUser, get_current_user, get_optional_user, require_admin
from app.database.session import get_db
from app.schemas.interaction import CommentCreate, CommentModerate, CommentRead, LikeStatus, Message
from app.services import interaction_service


router = APIRouter(tags=["interactions"])


@router.get("/videos/{video_id}/likes", response_model=LikeStatus)
def get_likes(
    video_id: int,
    current_user: CurrentUser | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    return interaction_service.like_status(
        db,
        video_id,
        user_id=current_user.id if current_user else None,
    )


@router.post("/videos/{video_id}/like", response_model=LikeStatus)
def like_video(
    video_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    interaction_service.like_video(db, video_id, current_user.id)
    return interaction_service.like_status(db, video_id, current_user.id)


@router.delete("/videos/{video_id}/like", response_model=LikeStatus)
def unlike_video(
    video_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    interaction_service.unlike_video(db, video_id, current_user.id)
    return interaction_service.like_status(db, video_id, current_user.id)


@router.get("/videos/{video_id}/comments", response_model=list[CommentRead])
def get_video_comments(
    video_id: int,
    current_user: CurrentUser | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    include_hidden = current_user is not None and current_user.role == "admin"
    return interaction_service.list_comments(db, video_id, include_hidden=include_hidden)


@router.post(
    "/videos/{video_id}/comments",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
)
def add_comment(
    video_id: int,
    payload: CommentCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return interaction_service.create_comment(db, video_id, payload, current_user)


@router.get("/comments", response_model=list[CommentRead])
def get_all_comments(
    _: CurrentUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return interaction_service.list_all_comments(db)


@router.delete("/comments/{comment_id}", response_model=Message)
def delete_comment(
    comment_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    comment = interaction_service.get_comment_or_404(db, comment_id)
    if current_user.role != "admin" and comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only author or admin can delete comment",
        )
    interaction_service.delete_comment(db, comment)
    return {"detail": "Comment deleted"}


@router.patch("/comments/{comment_id}/moderate", response_model=CommentRead)
def moderate_comment(
    comment_id: int,
    payload: CommentModerate,
    _: CurrentUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    comment = interaction_service.get_comment_or_404(db, comment_id)
    return interaction_service.moderate_comment(db, comment, payload.is_hidden)
