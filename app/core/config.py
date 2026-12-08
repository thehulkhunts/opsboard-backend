from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "OpsBoard API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Backend API for the OpsBoard application"

    POSTGRES_DB: str = "opsboard"
    POSTGRES_USER: str = "opsboard_user"
    POSTGRES_PASSWORD: str

    DB_HOST: str = "localhost"
    DB_PORT: int = 5432

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
