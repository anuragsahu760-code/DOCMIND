"""Clean document text and split it into overlapping word chunks."""

import re

from utils.config import get_settings


def clean_text(text: str) -> str:
    """Normalize whitespace and remove control characters."""
    text = text.replace("\x00", " ")
    text = re.sub(r"[\t\r\f\v ]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def split_text(text: str, chunk_size: int | None = None,
               overlap: int | None = None) -> list[str]:
    """Split text by words with a fixed overlap between chunks."""
    settings = get_settings()
    size = chunk_size or settings.chunk_size
    shared = settings.chunk_overlap if overlap is None else overlap
    if size < 1 or shared < 0 or shared >= size:
        raise ValueError("Chunk size must be positive and overlap smaller than it.")

    words = clean_text(text).split()
    if not words:
        return []
    step = size - shared
    return [" ".join(words[start:start + size])
            for start in range(0, len(words), step)]


def transform_documents(documents: list[dict[str, str]]) -> list[dict[str, str | int]]:
    """Turn extracted documents into chunks with filenames and indexes."""
    chunks = []
    for document in documents:
        for index, text in enumerate(split_text(document["text"])):
            chunks.append({"filename": document["filename"], "text": text,
                           "chunk_index": index})
    return chunks
