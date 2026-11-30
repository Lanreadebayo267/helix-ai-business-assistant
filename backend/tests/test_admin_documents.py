import pytest
from fastapi.testclient import TestClient

from backend.api.main import create_app


class FakeVectorStore:
    def __init__(self):
        self.documents = [
            {
                "filename": "business_overview.txt",
                "file_type": "txt",
                "chunks": 2,
            },
            {
                "filename": "custom_orders.txt",
                "file_type": "txt",
                "chunks": 3,
            },
        ]

    def list_documents(self):
        return self.documents.copy()

    def count_documents(self):
        return sum(document["chunks"] for document in self.documents)

    def delete_document(self, source):
        for document in self.documents:
            if document["filename"] == source:
                deleted_chunks = document["chunks"]
                self.documents.remove(document)
                return deleted_chunks

        return 0


@pytest.fixture
def vector_store():
    return FakeVectorStore()


@pytest.fixture
def client(vector_store):
    app = create_app(
        vector_store=vector_store,
        admin_token="test-admin-token",
    )
    return TestClient(app)


def test_list_documents_success(client):
    response = client.get(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": "test-admin-token"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_documents"] == 2
    assert data["total_chunks"] == 5
    assert len(data["documents"]) == 2


def test_list_documents_requires_authentication(client):
    response = client.get("/api/v1/admin/documents")

    assert response.status_code == 401


def test_list_documents_rejects_invalid_token(client):
    response = client.get(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": "wrong-token"},
    )

    assert response.status_code == 401


def test_list_documents_requires_configured_token():
    app = create_app(
        vector_store=FakeVectorStore(),
        admin_token="",
    )
    test_client = TestClient(app)

    response = test_client.get(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": "test-admin-token"},
    )

    assert response.status_code == 503


def test_list_documents_requires_vector_store():
    app = create_app(admin_token="test-admin-token")
    test_client = TestClient(app)

    response = test_client.get(
        "/api/v1/admin/documents",
        headers={"X-Admin-Token": "test-admin-token"},
    )

    assert response.status_code == 503


def test_delete_document_success(client, vector_store):
    response = client.delete(
        "/api/v1/admin/documents/business_overview.txt",
        headers={"X-Admin-Token": "test-admin-token"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "business_overview.txt"
    assert data["chunks_deleted"] == 2

    remaining_documents = vector_store.list_documents()

    assert len(remaining_documents) == 1
    assert remaining_documents[0]["filename"] == "custom_orders.txt"


def test_delete_document_requires_authentication(client):
    response = client.delete(
        "/api/v1/admin/documents/business_overview.txt"
    )

    assert response.status_code == 401


def test_delete_nonexistent_document_returns_404(client):
    response = client.delete(
        "/api/v1/admin/documents/missing.txt",
        headers={"X-Admin-Token": "test-admin-token"},
    )

    assert response.status_code == 404


def test_delete_document_requires_vector_store():
    app = create_app(admin_token="test-admin-token")
    test_client = TestClient(app)

    response = test_client.delete(
        "/api/v1/admin/documents/business_overview.txt",
        headers={"X-Admin-Token": "test-admin-token"},
    )

    assert response.status_code == 503