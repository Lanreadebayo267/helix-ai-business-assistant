import pytest

from backend.embeddings.embedding_service import EmbeddingService


class FakeEmbeddingModel:
    """A lightweight FastEmbed substitute for unit tests."""

    def embed(self, texts):
        return iter([
            [3.0, 0.0, 4.0]
            for _ in texts
        ])


@pytest.fixture
def embedding_service(monkeypatch):
    monkeypatch.setattr(
        "backend.embeddings.embedding_service.TextEmbedding",
        lambda model_name: FakeEmbeddingModel(),
    )

    return EmbeddingService()


def test_embed_documents(embedding_service):
    embeddings = embedding_service.embed_documents([
        "Custom fashion design",
        "Fashion consultation",
    ])

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 3
    assert embeddings[0] == [0.6, 0.0, 0.8]


def test_embed_empty_document_list(embedding_service):
    assert embedding_service.embed_documents([]) == []


def test_embed_query(embedding_service):
    embedding = embedding_service.embed_query(
        "How can I book a consultation?"
    )

    assert len(embedding) == 3
    assert embedding == [0.6, 0.0, 0.8]


def test_embed_empty_query(embedding_service):
    with pytest.raises(ValueError, match="cannot be empty"):
        embedding_service.embed_query("   ")


def test_default_model_and_device(embedding_service):
    assert (
        embedding_service.model_name
        == "sentence-transformers/all-MiniLM-L6-v2"
    )
    assert embedding_service.device == "cpu"