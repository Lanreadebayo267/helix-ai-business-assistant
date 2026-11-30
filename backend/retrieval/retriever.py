
from backend.vectorstore.chroma_store import ChromaVectorStore


class Retriever:
    """Retrieves relevant knowledge-base chunks for a user query."""

    def __init__(
        self,
        vector_store: ChromaVectorStore,
        top_k: int = 3,
    ):
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        self.vector_store = vector_store
        self.top_k = top_k

    def retrieve(self, query: str) -> list[dict]:
        """
        Retrieve the most relevant knowledge-base chunks.

        Args:
            query: The customer's question.

        Returns:
            A list of matching document chunks and their metadata.
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        return self.vector_store.search(
            query=query.strip(),
            n_results=self.top_k,
        )
