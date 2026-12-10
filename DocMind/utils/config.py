"""Load project settings from the local .env file."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    """Application settings supplied through environment variables."""

    docs_dir: Path
    chroma_dir: Path
    ollama_url: str
    ollama_chat_model: str
    ollama_embedding_model: str
    embedding_dimensions: int
    solr_url: str
    solr_schema_path: Path
    chroma_collection: str
    chunk_size: int
    chunk_overlap: int
    rrf_k: int
    api_url: str


def get_settings() -> Settings:
    """Return settings, raising a clear error for missing values."""
    required = (
        "DOCS_DIR",
        "CHROMA_DIR",
        "OLLAMA_URL",
        "OLLAMA_CHAT_MODEL",
        "OLLAMA_EMBEDDING_MODEL",
        "EMBEDDING_DIMENSIONS",
        "SOLR_URL",
        "SOLR_SCHEMA_PATH",
        "CHROMA_COLLECTION",
        "CHUNK_SIZE",
        "CHUNK_OVERLAP",
        "RRF_K",
        "API_URL",
    )
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise ValueError(f"Missing .env settings: {', '.join(missing)}")

    def project_path(name: str) -> Path:
        path = Path(os.environ[name])
        return path if path.is_absolute() else PROJECT_ROOT / path

    return Settings(
        docs_dir=project_path("DOCS_DIR"),
        chroma_dir=project_path("CHROMA_DIR"),
        ollama_url=os.environ["OLLAMA_URL"].rstrip("/"),
        ollama_chat_model=os.environ["OLLAMA_CHAT_MODEL"],
        ollama_embedding_model=os.environ["OLLAMA_EMBEDDING_MODEL"],
        embedding_dimensions=int(os.environ["EMBEDDING_DIMENSIONS"]),
        solr_url=os.environ["SOLR_URL"].rstrip("/"),
        solr_schema_path=project_path("SOLR_SCHEMA_PATH"),
        chroma_collection=os.environ["CHROMA_COLLECTION"],
        chunk_size=int(os.environ["CHUNK_SIZE"]),
        chunk_overlap=int(os.environ["CHUNK_OVERLAP"]),
        rrf_k=int(os.environ["RRF_K"]),
        api_url=os.environ["API_URL"].rstrip("/"),
    )
