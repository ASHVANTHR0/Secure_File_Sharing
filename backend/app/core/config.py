from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Secure File Sharing System"
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost/secure_file_sharing"
    SECRET_KEY: str = "secret-key-for-jwt-tokens-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    UPLOAD_DIR: str = "uploads"
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin"

    class Config:
        env_file = ".env"

settings = Settings()
