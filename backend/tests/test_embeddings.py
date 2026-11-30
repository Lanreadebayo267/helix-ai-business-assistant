
import numpy as np
import pytest

from backend.embeddings.embedding_service import EmbeddingService


class FakeEmbeddingModel:
    """A lightweight model substitute for unit tests."""

    def encode(
        self,
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
    ):
        return np.array([
            [0.1, 0.2, 0.3]
            for _ in texts
        ])


@pytest.fixture
def embedding_service(monkeypatch):
    monkeypatch.setattr(
        "backend.embeddings.embedding_service.SentenceTransformer",
        lambda model_name, device: FakeEmbeddingModel(),
    )

    return EmbeddingService()


def test_embed_documents(embedding_service):
    embeddings = embedding_service.embed_documents([
        "Custom fashion design",
        "Fashion consultation",
    ])

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 3
    assert embeddings[0] == [0.1, 0.2, 0.3]


def test_embed_empty_document_list(embedding_service):
    assert embedding_service.embed_documents([]) == []


def test_embed_query(embedding_service):
    embedding = embedding_service.embed_query(
        "How can I book a consultation?"
    )

    assert len(embedding) == 3
    assert embedding == [0.1, 0.2, 0.3]


def test_embed_empty_query(embedding_service):
    with pytest.raises(ValueError, match="cannot be empty"):
        embedding_service.embed_query("   ")


def test_default_model_and_device(embedding_service):
    assert (
        embedding_service.model_name
        == "sentence-transformers/all-MiniLM-L6-v2"
    )
    assert embedding_service.device == "cpu"
