"""Embed chunks and store them in Solr and ChromaDB."""

import hashlib
import json
from pathlib import Path
from typing import Any

import chromadb
import requests
from ollama import Client

from utils.config import get_settings


class VectorDimensionError(ValueError):
    """Raised when a stored vector field does not match the configured size."""


def _chunk_id(filename: str, index: int, text: str) -> str:
    """Build a repeatable identifier so re-ingestion replaces old chunks."""
    key = f"{filename}\0{index}\0{text}".encode("utf-8")
    return hashlib.sha256(key).hexdigest()


def _schema_operations(schema: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert the local schema description into Solr Schema API requests."""
    operations = []
    for field_type in schema["field_types"]:
        operations.append({"add-field-type": field_type})
    for field in schema["fields"]:
        operations.append({"add-field": field})
    return operations


def ensure_solr_schema() -> None:
    """Create configured Solr fields and reject a conflicting vector size."""
    settings = get_settings()
    schema = json.loads(settings.solr_schema_path.read_text(encoding="utf-8"))
    configured_dimension = next(
        (item.get("vectorDimension") for item in schema["field_types"]
         if item.get("class") == "solr.DenseVectorField"), None
    )
    if configured_dimension != settings.embedding_dimensions:
        raise VectorDimensionError(
            f"Solr schema is configured for {configured_dimension} dimensions; "
            f"DocMind expects {settings.embedding_dimensions}."
        )
    schema_url = f"{settings.solr_url}/schema"

    try:
        existing = requests.get(f"{schema_url}/fields/embedding?showDefaults=true",
                                timeout=10)
        if existing.ok:
            field_data = existing.json()["field"]
            type_name = field_data.get("type")
            field_type = requests.get(f"{schema_url}/fieldtypes/{type_name}", timeout=10)
            field_type.raise_for_status()
            actual = field_type.json()["fieldType"].get("vectorDimension")
            if actual is not None and int(actual) != settings.embedding_dimensions:
                raise VectorDimensionError(
                    f"Solr embedding field is {actual}-dimensional; expected "
                    f"{settings.embedding_dimensions}. Recreate the Solr field/core."
                )
    except requests.RequestException as error:
        raise RuntimeError(f"Could not inspect Solr schema: {error}") from error

    for operation in _schema_operations(schema):
        response = requests.post(schema_url, json=operation, timeout=10)
        if response.ok:
            continue
        # A matching field/type already exists, so keep setup re-runnable.
        detail = response.text.lower()
        if "already" in detail or "exists" in detail or "duplicate" in detail:
            continue
        response.raise_for_status()


def _embed(texts: list[str]) -> list[list[float]]:
    """Create local embeddings and validate their configured dimension."""
    settings = get_settings()
    client = Client(host=settings.ollama_url)
    response = client.embed(model=settings.ollama_embedding_model, input=texts)
    vectors = response.embeddings if hasattr(response, "embeddings") else response["embeddings"]
    for vector in vectors:
        if len(vector) != settings.embedding_dimensions:
            raise VectorDimensionError(
                f"Embedding model returned {len(vector)} dimensions; expected "
                f"{settings.embedding_dimensions}. Check the model and existing index."
            )
    return vectors


def load_chunks(chunks: list[dict[str, Any]]) -> int:
    """Replace prior chunks for each touched file in both local indexes."""
    if not chunks:
        return 0

    settings = get_settings()
    ensure_solr_schema()
    texts = [str(chunk["text"]) for chunk in chunks]
    vectors = _embed(texts)
    ids = [_chunk_id(str(chunk["filename"]), int(chunk["chunk_index"]), text)
           for chunk, text in zip(chunks, texts)]
    filenames = sorted({str(chunk["filename"]) for chunk in chunks})

    chroma = chromadb.PersistentClient(path=str(settings.chroma_dir))
    collection = chroma.get_or_create_collection(settings.chroma_collection)
    stored = collection.peek(limit=1, include=["embeddings"])
    stored_vectors = stored.get("embeddings")
    if stored_vectors is not None and len(stored_vectors):
        old_dimension = len(stored_vectors[0])
        if old_dimension != settings.embedding_dimensions:
            raise VectorDimensionError(
                f"ChromaDB contains {old_dimension}-dimensional vectors; expected "
                f"{settings.embedding_dimensions}. Clear the local Chroma data."
            )
    for filename in filenames:
        old = collection.get(where={"filename": filename}, include=[])
        if old["ids"]:
            collection.delete(ids=old["ids"])

    # Remove the previous version of each touched file from Solr before adding it.
    for filename in filenames:
        matches = requests.get(
            settings.solr_url,
            params={"q": "filename:\"" + filename.replace('"', r'\"') + "\"",
                    "fl": "id", "rows": 10000, "wt": "json"}, timeout=20,
        )
        matches.raise_for_status()
        old_ids = [doc["id"] for doc in matches.json()["response"]["docs"]]
        if old_ids:
            removed = requests.post(
                f"{settings.solr_url}/update?commit=true",
                json={"delete": old_ids}, timeout=20,
            )
            removed.raise_for_status()

    solr_docs = []
    for chunk, chunk_id, vector in zip(chunks, ids, vectors):
        doc = {"id": chunk_id, "filename": str(chunk["filename"]),
               "content": str(chunk["text"]), "chunk_index": int(chunk["chunk_index"]),
               "embedding": vector}
        solr_docs.append(doc)

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=vectors,
        metadatas=[{"filename": str(chunk["filename"]),
                    "chunk_index": int(chunk["chunk_index"])} for chunk in chunks],
    )
    response = requests.post(f"{settings.solr_url}/update?commit=true",
                             json=solr_docs, timeout=30)
    response.raise_for_status()
    return len(chunks)


def ingest_folder() -> int:
    """Extract, transform, and load all current source documents."""
    from ingest.extract import extract_documents
    from ingest.transform import transform_documents

    return load_chunks(transform_documents(extract_documents()))
