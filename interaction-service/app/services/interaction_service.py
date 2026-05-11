from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.security import CurrentUser
from app.models.interaction import Comment, Like
from app.schemas.interaction import CommentCreate


def get_comment_or_404(db: Session, comment_id: int) -> Comment:
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment


def list_comments(db: Session, video_id: int, include_hidden: bool = False) -> list[Comment]:
    query = db.query(Comment).filter(Comment.video_id == video_id)
    if not include_hidden:
        query = query.filter(Comment.is_hidden.is_(False))
    return query.order_by(Comment.created_at.asc()).all()


def list_all_comments(db: Session) -> list[Comment]:
    return db.query(Comment).order_by(Comment.created_at.desc()).all()


def create_comment(
    db: Session,
    video_id: int,
    payload: CommentCreate,
    current_user: CurrentUser,
) -> Comment:
    comment = Comment(
        video_id=video_id,
        user_id=current_user.id,
        username=current_user.username or f"user-{current_user.id}",
        text=payload.text,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def delete_comment(db: Session, comment: Comment) -> None:
    db.delete(comment)
    db.commit()


def moderate_comment(db: Session, comment: Comment, is_hidden: bool) -> Comment:
    comment.is_hidden = is_hidden
    db.commit()
    db.refresh(comment)
    return comment


def like_video(db: Session, video_id: int, user_id: int) -> None:
    existing = db.query(Like).filter(Like.video_id == video_id, Like.user_id == user_id).first()
    if existing:
        return
    db.add(Like(video_id=video_id, user_id=user_id))
    db.commit()


def unlike_video(db: Session, video_id: int, user_id: int) -> None:
    existing = db.query(Like).filter(Like.video_id == video_id, Like.user_id == user_id).first()
    if existing:
        db.delete(existing)
        db.commit()


def like_status(db: Session, video_id: int, user_id: int | None) -> dict:
    likes_count = db.query(Like).filter(Like.video_id == video_id).count()
    liked_by_me = False
    if user_id is not None:
        liked_by_me = (
            db.query(Like)
            .filter(Like.video_id == video_id, Like.user_id == user_id)
            .first()
            is not None
        )
    return {
        "video_id": video_id,
        "likes_count": likes_count,
        "liked_by_me": liked_by_me,
    }
