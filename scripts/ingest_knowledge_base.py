
from pathlib import Path

from backend.ingestion.ingestion_service import IngestionService
from backend.vectorstore.chroma_store import ChromaVectorStore


DOCUMENTS_DIR = Path("knowledge_base/documents")

SUPPORTED_FORMATS = {".pdf", ".txt", ".docx"}


def main():
    documents = sorted(
        file
        for file in DOCUMENTS_DIR.iterdir()
        if file.is_file() and file.suffix.lower() in SUPPORTED_FORMATS
    )

    if len(documents) < 5:
        raise RuntimeError(
            f"Expected at least 5 knowledge-base documents, "
            f"but found {len(documents)}."
        )

    print(f"Found {len(documents)} knowledge-base documents.")

    print("\nLoading embedding model and connecting to ChromaDB...")

    vector_store = ChromaVectorStore()
    ingestion_service = IngestionService(vector_store)

    total_chunks = 0

    for document in documents:
        print(f"\nIngesting: {document.name}")

        result = ingestion_service.ingest_document(document)

        print(f"Chunks created: {result['chunks_created']}")
        print(f"Chunks stored: {result['chunks_stored']}")

        total_chunks += result["chunks_stored"]

    print("\nKnowledge base ingestion completed!")

    print(f"Documents processed: {len(documents)}")
    print(f"Chunks stored during this run: {total_chunks}")
    print(f"Total chunks in ChromaDB: {vector_store.count_documents()}")


if __name__ == "__main__":
    main()
