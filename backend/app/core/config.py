from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    redis_url: str = "redis://localhost:6379/0"
    github_webhook_secret: str = "dev-secret"
    database_url: str = "sqlite:///./data/platform.db"
    cors_origins: str = "http://localhost:5173"

    class Config:
        env_file = ".env"


settings = Settings()
