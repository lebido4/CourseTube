from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database.session import Base, SessionLocal, engine
from app.models.user import User
from app.routers import auth, users
from app.services.user_service import ensure_admin_user


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_admin_user(
            db,
            settings.admin_username,
            settings.admin_email,
            settings.admin_password,
        )
    finally:
        db.close()
    yield


app = FastAPI(title="Auth/User Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "auth-service"}
