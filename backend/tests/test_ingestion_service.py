import pytest

from backend.ingestion import ingestion_service
from backend.ingestion.ingestion_service import IngestionService


class FakeVectorStore:
    """A simple vector store for testing ingestion."""

    def __init__(self, stored_count=None, error=None):
        self.chunks = None
        self.stored_count = stored_count
        self.error = error

    def add_documents(self, chunks):
        if self.error:
            raise self.error

        self.chunks = chunks
        return (
            len(chunks)
            if self.stored_count is None
            else self.stored_count
        )


@pytest.fixture
def sample_chunks():
    return [
        {
            "chunk_id": "services.txt_0",
            "text": "StyleJenich creates custom outfits.",
            "metadata": {
                "source": "services.txt",
                "file_type": "txt",
                "chunk_index": 0,
            },
        },
        {
            "chunk_id": "services.txt_1",
            "text": "Customers can discuss their designs.",
            "metadata": {
                "source": "services.txt",
                "file_type": "txt",
                "chunk_index": 1,
            },
        },
    ]


def test_ingest_document_processes_and_stores_chunks(
    monkeypatch, tmp_path, sample_chunks
):
    fake_store = FakeVectorStore()

    def fake_process_document(file_path, chunk_size, overlap):
        assert file_path == tmp_path / "services.txt"
        assert chunk_size == 180
        assert overlap == 30
        return sample_chunks

    monkeypatch.setattr(
        ingestion_service,
        "process_document",
        fake_process_document,
    )

    service = IngestionService(fake_store)

    result = service.ingest_document(tmp_path / "services.txt")

    assert fake_store.chunks == sample_chunks
    assert result == {
        "source": "services.txt",
        "file_type": "txt",
        "chunks_created": 2,
        "chunks_stored": 2,
        "characters_processed": sum(
            len(chunk["text"]) for chunk in sample_chunks
        ),
    }


def test_ingest_document_returns_storage_count(
    monkeypatch, tmp_path, sample_chunks
):
    fake_store = FakeVectorStore(stored_count=1)

    monkeypatch.setattr(
        ingestion_service,
        "process_document",
        lambda **kwargs: sample_chunks,
    )

    service = IngestionService(fake_store)

    result = service.ingest_document(tmp_path / "services.txt")

    assert result["chunks_created"] == 2
    assert result["chunks_stored"] == 1


def test_ingest_document_uses_custom_chunk_settings(
    monkeypatch, tmp_path, sample_chunks
):
    fake_store = FakeVectorStore()
    received_arguments = {}

    def fake_process_document(file_path, chunk_size, overlap):
        received_arguments["file_path"] = file_path
        received_arguments["chunk_size"] = chunk_size
        received_arguments["overlap"] = overlap
        return sample_chunks

    monkeypatch.setattr(
        ingestion_service,
        "process_document",
        fake_process_document,
    )

    service = IngestionService(fake_store)

    service.ingest_document(
        tmp_path / "services.txt",
        chunk_size=250,
        overlap=40,
    )

    assert received_arguments["chunk_size"] == 250
    assert received_arguments["overlap"] == 40


def test_ingest_document_propagates_processing_error(
    monkeypatch, tmp_path
):
    fake_store = FakeVectorStore()

    def fail_processing(**kwargs):
        raise ValueError("Document could not be processed.")

    monkeypatch.setattr(
        ingestion_service,
        "process_document",
        fail_processing,
    )

    service = IngestionService(fake_store)

    with pytest.raises(
        ValueError,
        match="Document could not be processed.",
    ):
        service.ingest_document(tmp_path / "missing.txt")

    assert fake_store.chunks is None


def test_ingest_document_propagates_storage_error(
    monkeypatch, tmp_path, sample_chunks
):
    fake_store = FakeVectorStore(
        error=RuntimeError("Database storage failed.")
    )

    monkeypatch.setattr(
        ingestion_service,
        "process_document",
        lambda **kwargs: sample_chunks,
    )

    service = IngestionService(fake_store)

    with pytest.raises(
        RuntimeError,
        match="Database storage failed.",
    ):
        service.ingest_document(tmp_path / "services.txt")