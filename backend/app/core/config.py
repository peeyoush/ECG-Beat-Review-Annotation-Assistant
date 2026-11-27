from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    api_version: str = "1.0.0"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"
    cors_origins_raw: str = "http://localhost:5173,http://localhost:3000"
    upload_max_bytes: int = 104_857_600  # 100 MB per upload request
    retention_hours: int = 168  # 7 days
    database_url: str = "postgresql+psycopg://ecg_app:change_this_local_password@localhost:5432/ecg_annotator"
    model_artifact_path: str = "app/model_artifacts/m7_final_ecg_pipeline.joblib"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins_raw.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
