from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    groq_api_key: str | None = None
    groq_base_url: str | None = None
    groq_model: str = "openai/gpt-oss-20b"
    pinecone_api_key: str | None = None
    pinecone_index: str = "document-summaries"
    pinecone_cloud: str = "aws"
    pinecone_region: str = "us-east-1"
    vector_storage_enabled: bool = False
    summary_workers: int = 4
    allowed_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    uploads_dir: Path = PROJECT_ROOT / "uploads"
    outputs_dir: Path = PROJECT_ROOT / "outputs"

    model_config = SettingsConfigDict(
        env_file=(PROJECT_ROOT / ".env", BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
    )

    def document_output_dir(self, document_id: str) -> Path:
        return self.outputs_dir / document_id


settings = Settings()
