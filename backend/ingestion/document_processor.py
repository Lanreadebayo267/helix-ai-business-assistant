
from pathlib import Path

from backend.ingestion.document_loader import load_document
from backend.ingestion.text_chunker import chunk_text


def process_document(
    file_path: str | Path,
    chunk_size: int = 180,
    overlap: int = 30,
) -> list[dict]:
    """
    Extract a document, split it into chunks,
    and attach source metadata to every chunk.
    """

    document = load_document(file_path)

    chunks = chunk_text(
        document["text"],
        chunk_size=chunk_size,
        overlap=overlap,
    )

    processed_chunks = []

    for index, chunk in enumerate(chunks):
        processed_chunks.append({
            "chunk_id": f'{document["source"]}_{index}',
            "text": chunk,
            "metadata": {
                "source": document["source"],
                "file_type": document["file_type"],
                "chunk_index": index,
            },
        })

    return processed_chunks
