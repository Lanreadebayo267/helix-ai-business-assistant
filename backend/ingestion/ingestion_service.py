from pathlib import Path
from typing import Protocol

from backend.ingestion.document_processor import process_document


class VectorStoreProtocol(Protocol):
    """Defines the vector store operation required by this service."""

    def add_documents(self, chunks: list[dict]) -> int:
        ...


class IngestionService:
    """Coordinates document processing and vector database storage."""

    def __init__(self, vector_store: VectorStoreProtocol):
        self.vector_store = vector_store

    def ingest_document(
        self,
        file_path: str | Path,
        chunk_size: int = 180,
        overlap: int = 30,
    ) -> dict:
        """
        Process a document and store its chunks in the vector database.

        Returns a summary of the ingestion operation.
        """

        path = Path(file_path)

        chunks = process_document(
            file_path=path,
            chunk_size=chunk_size,
            overlap=overlap,
        )

        stored_count = self.vector_store.add_documents(chunks)

        return {
            "source": chunks[0]["metadata"]["source"],
            "file_type": chunks[0]["metadata"]["file_type"],
            "chunks_created": len(chunks),
            "chunks_stored": stored_count,
            "characters_processed": sum(
                len(chunk["text"]) for chunk in chunks
            ),
        }