from pathlib import Path

import chromadb

from backend.embeddings.embedding_service import EmbeddingService


class ChromaVectorStore:
    """
    Stores document chunks and their embeddings in ChromaDB.
    Supports persistent storage, semantic search, document listing,
    document deletion, and safe document replacement.
    """

    def __init__(
        self,
        persist_directory: str = "chroma_db/stylejenich",
        collection_name: str = "stylejenich_knowledge",
        embedding_service: EmbeddingService | None = None,
        client=None,
    ):
        self.persist_directory = Path(persist_directory)
        self.collection_name = collection_name
        self.embedding_service = (
            embedding_service or EmbeddingService()
        )

        if client is not None:
            self.client = client
        else:
            self.persist_directory.mkdir(
                parents=True,
                exist_ok=True,
            )

            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory)
            )

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(self, chunks: list[dict]) -> int:
        """
        Store document chunks and safely replace outdated chunks.

        Supports multiple documents in one batch.
        """

        if not chunks:
            return 0

        texts = [chunk["text"] for chunk in chunks]
        ids = [chunk["chunk_id"] for chunk in chunks]
        metadatas = [chunk["metadata"] for chunk in chunks]

        if any(not text.strip() for text in texts):
            raise ValueError("Document chunks cannot be empty.")

        if len(ids) != len(set(ids)):
            raise ValueError("Document chunk IDs must be unique.")

        if any(
            not metadata.get("source")
            for metadata in metadatas
        ):
            raise ValueError(
                "Every document chunk must include a source filename."
            )

        new_ids_by_source = {}

        for chunk_id, metadata in zip(ids, metadatas):
            source = metadata["source"]
            new_ids_by_source.setdefault(source, set()).add(chunk_id)

        # Generate embeddings before modifying existing records.
        embeddings = self.embedding_service.embed_documents(texts)

        # Insert or update all incoming chunks.
        self.collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        # Remove outdated chunks for each updated document.
        for source, new_ids in new_ids_by_source.items():
            existing = self.collection.get(
                where={"source": source},
            )

            stale_ids = [
                chunk_id
                for chunk_id in existing["ids"]
                if chunk_id not in new_ids
            ]

            if stale_ids:
                self.collection.delete(ids=stale_ids)

        return len(chunks)

    def search(
        self,
        query: str,
        n_results: int = 3,
    ) -> list[dict]:
        """Retrieve the most relevant document chunks."""

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if n_results <= 0:
            raise ValueError(
                "n_results must be greater than zero."
            )

        total_chunks = self.collection.count()

        if total_chunks == 0:
            return []

        query_embedding = self.embedding_service.embed_query(
            query.strip()
        )

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, total_chunks),
            include=[
                "documents",
                "metadatas",
                "distances",
            ],
        )

        matches = []

        for index, document in enumerate(results["documents"][0]):
            matches.append({
                "chunk_id": results["ids"][0][index],
                "text": document,
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index],
            })

        return matches

    def list_documents(self) -> list[dict]:
        """List unique documents and their stored chunk counts."""

        results = self.collection.get(
            include=["metadatas"]
        )

        documents = {}

        for metadata in results["metadatas"]:
            if not metadata:
                continue

            source = metadata.get("source")

            if not source:
                continue

            if source not in documents:
                documents[source] = {
                    "filename": source,
                    "file_type": metadata.get("file_type", ""),
                    "chunks": 0,
                }

            documents[source]["chunks"] += 1

        return sorted(
            documents.values(),
            key=lambda document: document["filename"].lower(),
        )

    def delete_document(self, source: str) -> int:
        """Delete all chunks associated with a document."""

        if not source or not source.strip():
            raise ValueError("Document source cannot be empty.")

        source = source.strip()

        existing = self.collection.get(
            where={"source": source},
            include=["metadatas"],
        )

        chunk_count = len(existing["ids"])

        if chunk_count == 0:
            return 0

        self.collection.delete(
            where={"source": source}
        )

        return chunk_count

    def count_documents(self) -> int:
        """Return the total number of stored document chunks."""

        return self.collection.count()