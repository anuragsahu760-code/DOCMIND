"""Find semantically similar chunks with Solr dense-vector KNN."""

import json

import requests
from ollama import Client

from utils.config import get_settings


def vector_search(query: str, top_k: int = 5) -> list[dict[str, object]]:
    """Embed a question locally and retrieve its nearest Solr vectors."""
    settings = get_settings()
    client = Client(host=settings.ollama_url)
    result = client.embed(model=settings.ollama_embedding_model, input=query)
    embeddings = result.embeddings if hasattr(result, "embeddings") else result["embeddings"]
    vector = embeddings[0]
    if len(vector) != settings.embedding_dimensions:
        raise ValueError(
            f"Query embedding has {len(vector)} dimensions; expected "
            f"{settings.embedding_dimensions}."
        )

    knn_query = f"{{!knn f=embedding topK={top_k}}}{json.dumps(vector)}"
    response = requests.get(
        f"{settings.solr_url}/select",
        params={"q": knn_query, "rows": top_k,
                "fl": "id,filename,content,chunk_index,score", "wt": "json"},
        timeout=20,
    )
    response.raise_for_status()
    docs = response.json()["response"]["docs"]
    return [{"id": doc["id"], "filename": doc["filename"],
             "text": doc["content"], "score": float(doc.get("score", 0.0)),
             "chunk_index": doc.get("chunk_index", 0)} for doc in docs]
