"""FastAPI endpoints for local ingestion, Q&A, and service health."""

import json
from collections.abc import Iterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from generation.llm import generate_answer, stream_answer
from generation.prompt import build_prompt
from ingest.load import ingest_folder
from retrieval.hybrid import hybrid_search
from utils.health_check import check_services

app = FastAPI(title="DocMind", description="Local document question answering")


class AskRequest(BaseModel):
    """Question and optional streaming preference."""

    question: str = Field(min_length=1)
    stream: bool = False


class Source(BaseModel):
    """A retrieved document chunk shown as an answer source."""

    filename: str
    score: float


class AskResponse(BaseModel):
    """Answer text and its retrieved source files."""

    answer: str
    sources: list[Source]


@app.get("/health")
def health() -> dict[str, object]:
    """Report whether configured local services are reachable."""
    statuses = check_services()
    return {"status": "ok" if all(statuses.values()) else "degraded",
            "services": statuses}


@app.post("/ingest")
def ingest() -> dict[str, int]:
    """Index documents currently saved under data/docs."""
    try:
        return {"chunks_ingested": ingest_folder()}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse | StreamingResponse:
    """Retrieve relevant chunks and generate a local answer."""
    try:
        chunks = hybrid_search(request.question.strip())
        prompt = build_prompt(request.question.strip(), chunks)
        sources = [Source(filename=str(chunk["filename"]),
                          score=float(chunk["score"])) for chunk in chunks]
        if request.stream:
            def events() -> Iterator[str]:
                yield "data: " + json.dumps({"sources": [s.model_dump() for s in sources]}) + "\n\n"
                for token in stream_answer(prompt):
                    yield "data: " + json.dumps({"token": token}) + "\n\n"
                yield "data: [DONE]\n\n"

            return StreamingResponse(events(), media_type="text/event-stream")
        return AskResponse(answer=generate_answer(prompt), sources=sources)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error
