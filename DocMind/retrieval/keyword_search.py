"""Search document chunks with Solr's BM25 text index."""

import requests

from utils.config import get_settings

SPECIAL_CHARS = set(r"+-!(){}[]^\"~*?:\\/ && ||")


def _escape_query(query: str) -> str:
    """Escape Solr query syntax characters inside a phrase."""
    return "".join("\\" + char if char in SPECIAL_CHARS else char for char in query)


def keyword_search(query: str, top_k: int = 5) -> list[dict[str, object]]:
    """Return the highest-scoring BM25 chunks with source filenames."""
    settings = get_settings()
    response = requests.get(
        f"{settings.solr_url}/select",
        params={"q": f'content:"{_escape_query(query)}"',
                "defType": "edismax", "qf": "content", "rows": top_k,
                "fl": "id,filename,content,chunk_index,score", "wt": "json"},
        timeout=20,
    )
    response.raise_for_status()
    docs = response.json()["response"]["docs"]
    return [{"id": doc["id"], "filename": doc["filename"],
             "text": doc["content"], "score": float(doc.get("score", 0.0)),
             "chunk_index": doc.get("chunk_index", 0)} for doc in docs]
