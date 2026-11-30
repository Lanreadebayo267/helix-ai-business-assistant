
import pytest

from backend.retrieval.retriever import Retriever


class FakeVectorStore:
    """A lightweight vector store for testing."""

    def __init__(self):
        self.last_query = None
        self.last_n_results = None

    def search(self, query, n_results=3):
        self.last_query = query
        self.last_n_results = n_results

        return [
            {
                "chunk_id": "faq_0",
                "text": "Customers can request custom outfits.",
                "metadata": {"source": "faq.txt"},
                "distance": 0.2,
            }
        ]


@pytest.fixture
def vector_store():
    return FakeVectorStore()


def test_retriever_returns_search_results(vector_store):
    retriever = Retriever(vector_store)

    results = retriever.retrieve("Can I request a custom outfit?")

    assert len(results) == 1
    assert results[0]["chunk_id"] == "faq_0"


def test_retriever_uses_default_top_k(vector_store):
    retriever = Retriever(vector_store)

    retriever.retrieve("What services are available?")

    assert vector_store.last_n_results == 3


def test_retriever_uses_custom_top_k(vector_store):
    retriever = Retriever(vector_store, top_k=5)

    retriever.retrieve("What services are available?")

    assert vector_store.last_n_results == 5


def test_retriever_strips_query_whitespace(vector_store):
    retriever = Retriever(vector_store)

    retriever.retrieve("  What services are available?  ")

    assert vector_store.last_query == "What services are available?"


def test_retriever_rejects_empty_query(vector_store):
    retriever = Retriever(vector_store)

    with pytest.raises(ValueError, match="Query cannot be empty"):
        retriever.retrieve("")


def test_retriever_rejects_whitespace_query(vector_store):
    retriever = Retriever(vector_store)

    with pytest.raises(ValueError, match="Query cannot be empty"):
        retriever.retrieve("   ")


def test_retriever_rejects_zero_top_k(vector_store):
    with pytest.raises(ValueError, match="top_k must be greater than zero"):
        Retriever(vector_store, top_k=0)


def test_retriever_rejects_negative_top_k(vector_store):
    with pytest.raises(ValueError, match="top_k must be greater than zero"):
        Retriever(vector_store, top_k=-1)
