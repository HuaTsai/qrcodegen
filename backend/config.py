from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    database_url: str = "sqlite:///qr_codes.db"
    base_url: str = "http://localhost:8000"
    token_length: int = 8
    cors_origins: list[str] = ["http://localhost:5173"]


settings = Settings()
