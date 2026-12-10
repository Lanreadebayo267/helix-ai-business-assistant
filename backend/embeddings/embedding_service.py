import math

from fastembed import TextEmbedding

class EmbeddingService:
    """
    Generates numerical embeddings for document chunks and questions.
    Uses FastEmbed for lightweight CPU-based inference.
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        device: str = "cpu",
    ):
        self.model_name = model_name
        self.device = device

        self.model = TextEmbedding(
            model_name=model_name,
        )

    @staticmethod
    def _normalize(embedding) -> list[float]:
        """Normalize an embedding vector to unit length."""

        vector = [float(value) for value in embedding]
        magnitude = math.sqrt(sum(value * value for value in vector))

        if magnitude == 0:
            raise ValueError("Cannot normalize a zero-length embedding.")

        return [value / magnitude for value in vector]

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Generate normalized embeddings for multiple text chunks."""

        if not texts:
            return []

        embeddings = self.model.embed(texts)

        return [
            self._normalize(embedding)
            for embedding in embeddings
        ]

    def embed_query(self, text: str) -> list[float]:
        """Generate a normalized embedding for a search question."""

        if not text.strip():
            raise ValueError("Query text cannot be empty.")

        embedding = next(self.model.embed([text]))

        return self._normalize(embedding)