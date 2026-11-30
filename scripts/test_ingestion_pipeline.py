from pathlib import Path
from tempfile import TemporaryDirectory

import chromadb

from backend.embeddings.embedding_service import EmbeddingService
from backend.ingestion.ingestion_service import IngestionService
from backend.vectorstore.chroma_store import ChromaVectorStore


def main():
    with TemporaryDirectory() as temporary_directory:
        document_path = Path(temporary_directory) / "test_services.txt"

        document_path.write_text(
            """
            A customer can request a custom fashion outfit.
            Customers may discuss their preferred design,
            fabric choices, and measurements.
            The fashion business creates outfits for
            different occasions.
            """,
            encoding="utf-8",
        )

        print("1. Loading the embedding model...")

        embedding_service = EmbeddingService(device="cpu")

        print("2. Connecting to ChromaDB...")

        client = chromadb.EphemeralClient()

        vector_store = ChromaVectorStore(
            collection_name="integration_test",
            embedding_service=embedding_service,
            client=client,
        )

        ingestion_service = IngestionService(vector_store)

        print("3. Ingesting the document...")

        result = ingestion_service.ingest_document(document_path)

        print("\nIngestion result:")
        print(result)

        assert result["chunks_created"] > 0
        assert result["chunks_stored"] == result["chunks_created"]

        print("\n4. Searching the vector database...")

        search_results = vector_store.search(
            "How can a customer request a custom outfit?",
            n_results=3,
        )

        assert search_results, "No search results were returned."

        print("\nRetrieved documents:")

        for match in search_results:
            print(f"\nSource: {match['metadata']['source']}")
            print(f"Text: {match['text']}")
            print(f"Distance: {match['distance']:.4f}")

        assert any(
            match["metadata"]["source"] == "test_services.txt"
            for match in search_results
        )

        print("\nSUCCESS: The complete ingestion pipeline works!")


if __name__ == "__main__":
    main()