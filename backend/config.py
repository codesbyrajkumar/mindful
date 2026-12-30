from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="MINDFUL_",
        extra="ignore",
    )

    provider_order: str = "gemini,groq"

    app_name: str = "Mindful"
    environment: str = "development"

    data_dir: Path = Path("data")
    report_dir: Path = Path("reports/generated")

    gemini_api_key: SecretStr = SecretStr("")
    groq_api_key: SecretStr = SecretStr("")

    gemini_model: str = "gemini-3.5-flash-lite"
    groq_model: str = "openai/gpt-oss-20b"

    max_tool_calls: int = Field(default=5, ge=1, le=5)
    max_ai_requests: int = Field(default=6, ge=1, le=20)
    max_workflow_tokens: int = Field(default=12000, ge=1000)
    workflow_timeout: int = Field(default=90, ge=10)
    provider_timeout: int = Field(default=25, ge=5)

    max_upload_mb: int = Field(default=20, ge=1, le=100)
    max_sql_rows: int = Field(default=500, ge=1, le=1000)
    sql_timeout: int = Field(default=3, ge=1, le=10)

    embedding_threads: int = Field(default=2, ge=1, le=4)
    embedding_batch_size: int = Field(default=16, ge=1, le=64)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    @property
    def app_db(self) -> Path:
        return self.data_dir / "mindful.db"

    @property
    def business_db(self) -> Path:
        return self.data_dir / "business.db"

    @property
    def upload_dir(self) -> Path:
        return self.data_dir / "uploads"

    @property
    def index_dir(self) -> Path:
        return self.data_dir / "indexes"

    @property
    def model_dir(self) -> Path:
        return self.data_dir / "models"

    def prepare_directories(self) -> None:
        for path in (
            self.data_dir,
            self.upload_dir,
            self.index_dir,
            self.model_dir,
            self.report_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    return Settings()
