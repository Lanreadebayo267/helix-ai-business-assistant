
import pytest
from fastapi.testclient import TestClient

from backend.api.main import create_app
from backend.conversation.conversation_manager import ConversationManager
from backend.conversation.conversation_service import ConversationService


class FakeRAGService:
    def __init__(self):
        self.should_fail = False

    def answer_question(self, question, conversation_history=None):
        if self.should_fail:
            raise RuntimeError("Simulated Gemini failure.")

        return {
            "answer": f"HELIX response to: {question}",
            "answerable": True,
            "sources": ["custom_orders.txt"],
            "evidence": [
                {
                    "source": "custom_orders.txt",
                    "quote": "Customers can select a sample outfit."
                }
            ]
        }


@pytest.fixture
def client(tmp_path):
    database_path = tmp_path / "api_test.db"

    manager = ConversationManager(database_path)
    rag = FakeRAGService()

    service = ConversationService(
        conversation_manager=manager,
        rag_service=rag
    )

    app = create_app(
        conversation_service=service,
        conversation_manager=manager
    )

    return TestClient(app)


def test_health_endpoint(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_conversation(client):
    response = client.post("/api/v1/conversations")

    assert response.status_code == 201
    assert response.json()["conversation_id"]
    assert response.json()["created_at"]


def test_send_chat_message(client):
    conversation = client.post("/api/v1/conversations").json()

    response = client.post(
        "/api/v1/chat",
        json={
            "conversation_id": conversation["conversation_id"],
            "message": "How can I order a custom outfit?"
        }
    )

    assert response.status_code == 200
    assert response.json()["answerable"] is True
    assert response.json()["sources"] == ["custom_orders.txt"]


def test_retrieve_conversation_history(client):
    conversation = client.post("/api/v1/conversations").json()
    conversation_id = conversation["conversation_id"]

    client.post(
        "/api/v1/chat",
        json={
            "conversation_id": conversation_id,
            "message": "Hello HELIX!"
        }
    )

    response = client.get(
        f"/api/v1/conversations/{conversation_id}/messages"
    )

    assert response.status_code == 200

    messages = response.json()["messages"]

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"


def test_chat_rejects_nonexistent_conversation(client):
    response = client.post(
        "/api/v1/chat",
        json={
            "conversation_id": "missing-conversation",
            "message": "Hello"
        }
    )

    assert response.status_code == 404


def test_history_rejects_nonexistent_conversation(client):
    response = client.get(
        "/api/v1/conversations/missing-conversation/messages"
    )

    assert response.status_code == 404


def test_chat_rejects_empty_message(client):
    conversation = client.post("/api/v1/conversations").json()

    response = client.post(
        "/api/v1/chat",
        json={
            "conversation_id": conversation["conversation_id"],
            "message": ""
        }
    )

    assert response.status_code == 422


def test_chat_rejects_missing_fields(client):
    response = client.post(
        "/api/v1/chat",
        json={"message": "Hello"}
    )

    assert response.status_code == 422
