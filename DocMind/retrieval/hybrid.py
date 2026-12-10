"""Merge lexical and semantic search rankings with reciprocal rank fusion."""

from retrieval.keyword_search import keyword_search
from retrieval.vector_search import vector_search
from utils.config import get_settings


def reciprocal_rank_fusion(
    result_lists: list[list[dict[str, object]]], rrf_k: int = 60
) -> list[dict[str, object]]:
    """Combine ranked result lists and order chunks by fused rank score."""
    combined: dict[str, dict[str, object]] = {}
    for results in result_lists:
        for rank, result in enumerate(results, start=1):
            key = str(result["id"])
            if key not in combined:
                combined[key] = {**result, "score": 0.0}
            combined[key]["score"] = float(combined[key]["score"]) + 1 / (rrf_k + rank)
    return sorted(combined.values(), key=lambda item: float(item["score"]), reverse=True)


def hybrid_search(query: str, top_k: int = 5) -> list[dict[str, object]]:
    """Return top chunks from BM25 and KNN using reciprocal rank fusion."""
    settings = get_settings()
    ranked = reciprocal_rank_fusion(
        [keyword_search(query, top_k), vector_search(query, top_k)], settings.rrf_k
    )
    return ranked[:top_k]
