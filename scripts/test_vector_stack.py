import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path


def main():
    print("Loading embedding model...")

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu",
    )

    database_path = Path("chroma_db/test_store")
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

    embeddings = model.encode(
        documents,
        normalize_embeddings=True,
    ).tolist()

    collection.upsert(
        ids=["doc1", "doc2", "doc3"],
        documents=documents,
        embeddings=embeddings,
    )

    print(f"Stored documents: {collection.count()}")

    question = "How can I book an appointment?"

    question_embedding = model.encode(
        [question],
        normalize_embeddings=True,
    ).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=2,
    )

    print("\nRetrieved documents:")

    for document in results["documents"][0]:
        print(f"- {document}")

    print("\nPersistent ChromaDB test completed successfully!")


if __name__ == "__main__":
    main()