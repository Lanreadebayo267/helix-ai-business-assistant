import sys
from pathlib import Path

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import chromadb

from backend.embeddings.embedding_service import EmbeddingService


def main():
    print("Loading HELIX FastEmbed embedding service...")

    embedding_service = EmbeddingService()

    database_path = PROJECT_ROOT / "chroma_db" / "test_store"
    database_path.mkdir(parents=True, exist_ok=True)

    print("Connecting to persistent ChromaDB...")

    client = chromadb.PersistentClient(
        path=str(database_path)
    )

    collection = client.get_or_create_collection(
        name="stylejenich_persistence_test",
        metadata={"hnsw:space": "cosine"},
    )

    documents = [
        "Customers can book a fashion consultation to discuss custom outfits.",
        "StyleJenich Fashion creates outfits for special occasions.",
        "Customers should provide their measurements when placing a custom order.",
    ]

    print("Generating document embeddings...")

    embeddings = embedding_service.embed_documents(documents)

    collection.upsert(
        ids=["doc1", "doc2", "doc3"],
        documents=documents,
        embeddings=embeddings,
    )

    print(f"Stored documents: {collection.count()}")
    print(f"Embedding dimensions: {len(embeddings[0])}")

    question = "How can I book an appointment?"
    query_embedding = embedding_service.embed_query(question)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=2,
        include=["documents", "distances"],
    )

    print("\nRetrieved documents:")

    for document, distance in zip(
        results["documents"][0],
        results["distances"][0],
    ):
        print(f"- {document}")
        print(f"  Cosine distance: {distance:.4f}")

    print("\nPersistent ChromaDB test completed successfully!")


if __name__ == "__main__":
    main()
