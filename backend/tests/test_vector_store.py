import uuid

import chromadb
import pytest

from backend.vectorstore.chroma_store import ChromaVectorStore


class FakeEmbeddingService:
    """Provides predictable vectors for testing."""

    def embed_documents(self, texts):
        return [
            [1.0, 0.0, 0.0] if "consultation" in text.lower()
            else [0.0, 1.0, 0.0]
            for text in texts
        ]

    def embed_query(self, text):
        if "appointment" in text.lower():
            return [1.0, 0.0, 0.0]

        return [0.0, 1.0, 0.0]


@pytest.fixture
def vector_store():
    client = chromadb.EphemeralClient()

    unique_collection_name = (
        f"test_knowledge_{uuid.uuid4().hex}"
    )

    return ChromaVectorStore(
        collection_name=unique_collection_name,
        embedding_service=FakeEmbeddingService(),
        client=client,
    )


def sample_chunks():
    return [
        {
            "chunk_id": "faq_0",
            "text": "Customers can book a fashion consultation.",
            "metadata": {
                "source": "faq.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        },
        {
            "chunk_id": "services_0",
            "text": "StyleJenich creates custom occasion outfits.",
            "metadata": {
                "source": "services.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        },
    ]


# EXISTING TESTS


def test_add_documents(vector_store):
    added = vector_store.add_documents(sample_chunks())

    assert added == 2
    assert vector_store.count_documents() == 2


def test_search_returns_relevant_document(vector_store):
    vector_store.add_documents(sample_chunks())

    results = vector_store.search(
        "How do I book an appointment?",
        n_results=2,
    )

    assert len(results) == 2
    assert results[0]["chunk_id"] == "faq_0"
    assert "consultation" in results[0]["text"]


def test_search_preserves_source_metadata(vector_store):
    vector_store.add_documents(sample_chunks())

    results = vector_store.search(
        "How do I book an appointment?"
    )

    assert results[0]["metadata"]["source"] == "faq.txt"
    assert results[0]["metadata"]["file_type"] == "txt"


def test_empty_document_list(vector_store):
    assert vector_store.add_documents([]) == 0
    assert vector_store.count_documents() == 0


def test_search_empty_collection(vector_store):
    assert vector_store.search("fashion consultation") == []


def test_empty_search_query(vector_store):
    with pytest.raises(ValueError, match="cannot be empty"):
        vector_store.search("   ")


def test_invalid_result_count(vector_store):
    with pytest.raises(ValueError, match="greater than zero"):
        vector_store.search(
            "fashion consultation",
            n_results=0,
        )


def test_upsert_does_not_duplicate_documents(vector_store):
    chunks = sample_chunks()

    vector_store.add_documents(chunks)
    vector_store.add_documents(chunks)

    assert vector_store.count_documents() == 2


# NEW DOCUMENT MANAGEMENT TESTS


def test_list_documents_returns_unique_documents(vector_store):
    vector_store.add_documents(sample_chunks())

    documents = vector_store.list_documents()

    assert len(documents) == 2

    assert documents == [
        {
            "filename": "faq.txt",
            "file_type": "txt",
            "chunks": 1,
        },
        {
            "filename": "services.txt",
            "file_type": "txt",
            "chunks": 1,
        },
    ]


def test_list_documents_counts_multiple_chunks(vector_store):
    chunks = [
        {
            "chunk_id": "faq_0",
            "text": "Customers can book a fashion consultation.",
            "metadata": {
                "source": "faq.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        },
        {
            "chunk_id": "faq_1",
            "text": "Customers can ask about fashion appointments.",
            "metadata": {
                "source": "faq.txt",
                "file_type": "txt",
                "chunk_index": 1,
            },
        },
    ]

    vector_store.add_documents(chunks)

    documents = vector_store.list_documents()

    assert len(documents) == 1
    assert documents[0]["filename"] == "faq.txt"
    assert documents[0]["chunks"] == 2


def test_delete_document_removes_only_selected_document(
    vector_store,
):
    vector_store.add_documents(sample_chunks())

    deleted = vector_store.delete_document("faq.txt")

    assert deleted == 1
    assert vector_store.count_documents() == 1

    remaining = vector_store.list_documents()

    assert len(remaining) == 1
    assert remaining[0]["filename"] == "services.txt"


def test_delete_nonexistent_document_returns_zero(
    vector_store,
):
    vector_store.add_documents(sample_chunks())

    deleted = vector_store.delete_document(
        "missing_document.txt"
    )

    assert deleted == 0
    assert vector_store.count_documents() == 2


def test_delete_document_rejects_empty_source(vector_store):
    with pytest.raises(ValueError, match="cannot be empty"):
        vector_store.delete_document("   ")


def test_reupload_removes_outdated_chunks(vector_store):
    original_chunks = [
        {
            "chunk_id": "faq_0",
            "text": "Customers can book a fashion consultation.",
            "metadata": {
                "source": "faq.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        },
        {
            "chunk_id": "faq_1",
            "text": "Customers can ask about fashion appointments.",
            "metadata": {
                "source": "faq.txt",
                "file_type": "txt",
                "chunk_index": 1,
            },
        },
        {
            "chunk_id": "services_0",
            "text": "StyleJenich creates custom occasion outfits.",
            "metadata": {
                "source": "services.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        },
    ]

    vector_store.add_documents(original_chunks)

    assert vector_store.count_documents() == 3

    updated_faq = [
        {
            "chunk_id": "faq_0",
            "text": "Updated FAQ information about consultations.",
            "metadata": {
                "source": "faq.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        }
    ]

    vector_store.add_documents(updated_faq)

    assert vector_store.count_documents() == 2

    documents = vector_store.list_documents()

    faq_document = next(
        document
        for document in documents
        if document["filename"] == "faq.txt"
    )

    assert faq_document["chunks"] == 1

    remaining_results = vector_store.collection.get(
        where={"source": "faq.txt"}
    )

    assert remaining_results["ids"] == ["faq_0"]


def test_batch_update_preserves_unmodified_documents(
    vector_store,
):
    vector_store.add_documents(sample_chunks())

    updated_chunks = [
        {
            "chunk_id": "faq_0",
            "text": "Updated consultation information.",
            "metadata": {
                "source": "faq.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        },
        {
            "chunk_id": "policies_0",
            "text": "StyleJenich provides custom fashion services.",
            "metadata": {
                "source": "policies.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        },
    ]

    vector_store.add_documents(updated_chunks)

    documents = vector_store.list_documents()

    filenames = [
        document["filename"]
        for document in documents
    ]

    assert filenames == [
        "faq.txt",
        "policies.txt",
        "services.txt",
    ]

    assert vector_store.count_documents() == 3