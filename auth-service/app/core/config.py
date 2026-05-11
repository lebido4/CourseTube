from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    jwt_secret: str = "change-me-for-course-work"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    admin_username: str = "admin"
    admin_email: str = "admin@example.com"
    admin_password: str = "admin12345"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
