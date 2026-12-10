"""Generate locally grounded answers with Ollama."""

from collections.abc import Iterator

from ollama import Client

from utils.config import get_settings


def generate_answer(prompt: str) -> str:
    """Return a complete response from the configured local chat model."""
    settings = get_settings()
    response = Client(host=settings.ollama_url).generate(
        model=settings.ollama_chat_model, prompt=prompt
    )
    text = response.response if hasattr(response, "response") else response["response"]
    return text.strip()


def stream_answer(prompt: str) -> Iterator[str]:
    """Yield response text as Ollama generates it."""
    settings = get_settings()
    events = Client(host=settings.ollama_url).generate(
        model=settings.ollama_chat_model, prompt=prompt, stream=True
    )
    for event in events:
        text = event.response if hasattr(event, "response") else event.get("response", "")
        if text:
            yield text
