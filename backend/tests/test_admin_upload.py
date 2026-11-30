
import pytest
from fastapi.testclient import TestClient

from backend.api.main import create_app, MAX_UPLOAD_SIZE


ADMIN_TOKEN = "test-admin-token-for-automated-tests"


class FakeIngestionService:
    def __init__(self):
        self.uploaded_files = []

    def ingest_document(self, file_path):
        from pathlib import Path

        path = Path(file_path)

        self.uploaded_files.append({
            "filename": path.name,
            "content": path.read_bytes(),
            "exists_during_processing": path.exists(),
        })

        return {
            "source": path.name,
            "file_type": path.suffix.lower().replace(".", ""),
            "chunks_created": 2,
            "chunks_stored": 2,
            "characters_processed": len(path.read_bytes()),
        }


@pytest.fixture
def ingestion_service():
    return FakeIngestionService()


@pytest.fixture
def client(ingestion_service):
    app = create_app(
        ingestion_service=ingestion_service,
        admin_token=ADMIN_TOKEN,
    )
    return TestClient(app)


def test_upload_valid_txt_document(client, ingestion_service):
    response = client.post(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": ADMIN_TOKEN},
        files={
            "file": (
                "business_notes.txt",
                b"StyleJenich Fashion custom orders.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["chunks_created"] == 2
    assert response.json()["chunks_stored"] == 2

    assert len(ingestion_service.uploaded_files) == 1
    uploaded = ingestion_service.uploaded_files[0]

    assert uploaded["filename"] == "business_notes.txt"
    assert uploaded["exists_during_processing"] is True
    assert uploaded["content"] == b"StyleJenich Fashion custom orders."


def test_upload_rejects_missing_admin_token(client):
    response = client.post(
        "/api/v1/admin/documents",
        files={
            "file": (
                "notes.txt",
                b"Some business information.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 401


def test_upload_rejects_invalid_admin_token(client):
    response = client.post(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": "incorrect-token"},
        files={
            "file": (
                "notes.txt",
                b"Some business information.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 401


def test_upload_rejects_unsupported_file_type(client):
    response = client.post(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": ADMIN_TOKEN},
        files={
            "file": (
                "malicious.exe",
                b"Not an accepted document.",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 400


def test_upload_rejects_empty_file(client):
    response = client.post(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": ADMIN_TOKEN},
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400


def test_upload_rejects_file_larger_than_10_mb(client):
    oversized_content = b"x" * (MAX_UPLOAD_SIZE + 1)

    response = client.post(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": ADMIN_TOKEN},
        files={
            "file": (
                "large.txt",
                oversized_content,
                "text/plain",
            )
        },
    )

    assert response.status_code == 413


def test_upload_returns_503_when_ingestion_is_unavailable():
    app = create_app(admin_token=ADMIN_TOKEN)
    test_client = TestClient(app)

    response = test_client.post(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": ADMIN_TOKEN},
        files={
            "file": (
                "notes.txt",
                b"Some business information.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 503
