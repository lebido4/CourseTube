from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import CurrentUser, require_admin
from app.database.session import get_db
from app.schemas.video import CategoryCreate, CategoryRead
from app.services import video_service


router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryRead])
def get_categories(db: Session = Depends(get_db)):
    return video_service.list_categories(db)


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def add_category(
    payload: CategoryCreate,
    _: CurrentUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return video_service.create_category(db, payload)
