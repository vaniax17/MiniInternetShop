from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    cache_url: str = "redis://localhost:6379"
    cache_debug: bool = True

    db_url: str = "postgresql+asyncpg://user:user@localhost:5432/"
    db_debug: bool = True
    db_name: str = "db"

    algorithm: str = "HS256"
    secret_key: str = "secret"

    class Config:
        env_file = ".env"


settings = Settings()