"""Build a grounded answer prompt from retrieved document chunks."""


def build_prompt(question: str, chunks: list[dict[str, object]]) -> str:
    """Format sources and ask the model to answer only from those sources."""
    if not chunks:
        context = "No document context was found."
    else:
        context = "\n\n".join(
            f"Source: {chunk['filename']}\n{chunk['text']}" for chunk in chunks
        )
    return (
        "Answer the question using only the document context below. Do not use "
        "outside knowledge. If the context does not contain the answer, reply "
        'exactly: "I don\'t know based on the documents". Cite the source filename '
        "for every factual answer.\n\n"
        f"DOCUMENT CONTEXT\n{context}\n\nQUESTION\n{question}\n\nANSWER"
    )
