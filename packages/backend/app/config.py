from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    anthropic_api_key: str = ""
    max_file_size_mb: int = 200
    allowed_origins: list[str] = ["http://localhost:3000"]
    upload_dir: str = "uploads"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
