from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    auth_service_url: str = "http://auth-service:8001"
    video_service_url: str = "http://video-service:8002"
    interaction_service_url: str = "http://interaction-service:8003"
    frontend_origin: str = "http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
