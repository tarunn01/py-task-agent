from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str
    database_url: str
    redis_url: str = "redis://localhost:6379"
    app_env: str = "development"
    log_level: str = "INFO"
    conversation_history_limit: int = 20

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
