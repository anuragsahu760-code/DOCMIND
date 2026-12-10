"""Check local Ollama, Solr, and Chroma services."""

import sys

import chromadb
import requests

from utils.config import get_settings


def check_services() -> dict[str, bool]:
    """Return whether each configured local service responds."""
    settings = get_settings()
    results: dict[str, bool] = {}

    try:
        response = requests.get(f"{settings.ollama_url}/api/tags", timeout=5)
        response.raise_for_status()
        results["Ollama"] = True
    except requests.RequestException:
        results["Ollama"] = False

    solr_admin_url = settings.solr_url.rsplit("/", 1)[0]
    try:
        response = requests.get(
            f"{solr_admin_url}/admin/info/system?wt=json", timeout=5
        )
        response.raise_for_status()
        results["Solr"] = True
    except requests.RequestException:
        results["Solr"] = False

    try:
        client = chromadb.PersistentClient(path=str(settings.chroma_dir))
        client.list_collections()
        results["ChromaDB"] = True
    except Exception:
        results["ChromaDB"] = False

    return results


if __name__ == "__main__":
    try:
        checks = check_services()
    except (ValueError, OSError) as error:
        print(f"Configuration error: {error}")
        sys.exit(1)

    for service, healthy in checks.items():
        print(f"{service}: {'OK' if healthy else 'NOT REACHABLE'}")
    sys.exit(0 if all(checks.values()) else 1)
