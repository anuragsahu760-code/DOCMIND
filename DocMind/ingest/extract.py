"""Read supported documents from the configured documents folder."""

from pathlib import Path

from docx import Document
from pypdf import PdfReader

from utils.config import get_settings

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def extract_file(path: Path) -> str:
    """Return text from one supported document."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    if suffix == ".docx":
        return "\n".join(paragraph.text for paragraph in Document(path).paragraphs)
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="replace")
    raise ValueError(f"Unsupported document type: {path.suffix}")


def extract_documents(folder: Path | None = None) -> list[dict[str, str]]:
    """Read supported files from a folder, in filename order."""
    docs_folder = folder or get_settings().docs_dir
    documents = []
    for path in sorted(docs_folder.iterdir()):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            documents.append({"filename": path.name, "text": extract_file(path)})
    return documents
