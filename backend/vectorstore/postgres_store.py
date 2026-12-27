from collections import defaultdict

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb


class PostgresVectorStore:
    """Stores and retrieves knowledge chunks using Supabase pgvector."""

    def __init__(self, database_url: str, embedding_service):
        if not database_url:
            raise ValueError("A PostgreSQL database URL is required.")

        self.database_url = database_url
        self.embedding_service = embedding_service

    def _connect(self):
        return psycopg.connect(
            self.database_url,
            row_factory=dict_row,
        )

    @staticmethod
    def _format_embedding(embedding: list[float]) -> str:
        if len(embedding) != 384:
            raise ValueError(
                "Embeddings must contain exactly 384 dimensions."
            )

        return "[" + ",".join(str(float(value)) for value in embedding) + "]"

    def add_documents(self, chunks: list[dict]) -> int:
        """Insert or update chunks and remove outdated chunks per document."""

        if not chunks:
            return 0

        grouped_chunks = defaultdict(list)

        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            source = metadata.get("source")

            if not source:
                raise ValueError("Every chunk must have a source.")

            grouped_chunks[source].append(chunk)

        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedding_service.embed_documents(texts)

        if len(embeddings) != len(chunks):
            raise ValueError("Embedding count does not match chunk count.")

        with self._connect() as connection:
            with connection.cursor() as cursor:
                for source, source_chunks in grouped_chunks.items():
                    chunk_ids = [chunk["chunk_id"] for chunk in source_chunks]

                    for chunk in source_chunks:
                        index = chunks.index(chunk)
                        metadata = chunk.get("metadata", {})

                        embedding = self._format_embedding(
                            embeddings[index]
                        )

                        cursor.execute(
                            """
                            INSERT INTO knowledge_chunks (
                                chunk_id,
                                content,
                                source,
                                file_type,
                                chunk_index,
                                metadata,
                                embedding
                            )
                            VALUES (
                                %s, %s, %s, %s, %s, %s,
                                %s::extensions.vector
                            )
                            ON CONFLICT (chunk_id)
                            DO UPDATE SET
                                content = EXCLUDED.content,
                                source = EXCLUDED.source,
                                file_type = EXCLUDED.file_type,
                                chunk_index = EXCLUDED.chunk_index,
                                metadata = EXCLUDED.metadata,
                                embedding = EXCLUDED.embedding
                            """,
                            (
                                chunk["chunk_id"],
                                chunk["text"],
                                source,
                                metadata.get("file_type", "unknown"),
                                metadata.get("chunk_index", 0),
                                Jsonb(metadata),
                                embedding,
                            ),
                        )

                    cursor.execute(
                        """
                        DELETE FROM knowledge_chunks
                        WHERE source = %s
                        AND NOT (chunk_id = ANY(%s))
                        """,
                        (source, chunk_ids),
                    )

        return len(chunks)

    def search(self, query: str, n_results: int = 3) -> list[dict]:
        """Retrieve the most relevant chunks using cosine similarity."""

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        if n_results <= 0:
            raise ValueError("n_results must be greater than zero.")

        embedding = self.embedding_service.embed_query(query.strip())
        formatted_embedding = self._format_embedding(embedding)

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT chunk_id, content, metadata, distance
                    FROM match_knowledge_chunks(
                        %s::extensions.vector,
                        %s
                    )
                    """,
                    (formatted_embedding, n_results),
                )

                rows = cursor.fetchall()

        return [
            {
                "chunk_id": row["chunk_id"],
                "text": row["content"],
                "metadata": row["metadata"],
                "distance": float(row["distance"]),
            }
            for row in rows
        ]

    def list_documents(self) -> list[dict]:
        """Return the uploaded documents and their chunk counts."""

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        source AS filename,
                        file_type,
                        COUNT(*) AS chunks
                    FROM knowledge_chunks
                    GROUP BY source, file_type
                    ORDER BY source
                    """
                )

                return cursor.fetchall()

    def delete_document(self, source: str) -> int:
        """Delete all chunks belonging to a document."""

        if not source or not source.strip():
            raise ValueError("Document source cannot be empty.")

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM knowledge_chunks
                    WHERE source = %s
                    """,
                    (source.strip(),),
                )

                return cursor.rowcount

    def count_documents(self) -> int:
        """Return the total number of stored knowledge chunks."""

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) AS total FROM knowledge_chunks"
                )

                return cursor.fetchone()["total"]