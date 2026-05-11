from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.database.session import get_db
from app.schemas.user import Token, UserCreate, UserLogin, UserRead
from app.services import user_service


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if user_service.get_user_by_username(db, payload.username):
        raise HTTPException(status_code=400, detail="Username already exists")
    if user_service.get_user_by_email(db, payload.email):
        raise HTTPException(status_code=400, detail="Email already exists")
    return user_service.create_user(db, payload)


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = user_service.authenticate_user(db, payload.login, payload.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid login or password",
        )
    return Token(access_token=create_access_token(user), user=user)
