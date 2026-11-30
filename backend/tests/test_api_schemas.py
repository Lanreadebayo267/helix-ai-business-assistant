
import pytest
from pydantic import ValidationError

from backend.schemas.api_schemas import (
    ChatRequest,
    ChatResponse,
    ConversationCreateResponse,
    ConversationHistoryResponse,
    DocumentUploadResponse,
    EvidenceItem,
    HealthResponse,
    MessageResponse,
)


def test_valid_chat_request():
    request = ChatRequest(
        conversation_id="conversation-123",
        message="How can I order a custom outfit?"
    )

    assert request.conversation_id == "conversation-123"
    assert request.message == "How can I order a custom outfit?"


def test_rejects_empty_conversation_id():
    with pytest.raises(ValidationError):
        ChatRequest(
            conversation_id="",
            message="Hello"
        )


def test_rejects_empty_chat_message():
    with pytest.raises(ValidationError):
        ChatRequest(
            conversation_id="conversation-123",
            message=""
        )


def test_rejects_message_over_4000_characters():
    with pytest.raises(ValidationError):
        ChatRequest(
            conversation_id="conversation-123",
            message="a" * 4001
        )


def test_conversation_create_response():
    response = ConversationCreateResponse(
        conversation_id="conversation-123",
        created_at="2026-11-26T08:00:00+00:00"
    )

    assert response.conversation_id == "conversation-123"


def test_evidence_item():
    evidence = EvidenceItem(
        source="custom_orders.txt",
        quote="Customers can select a sample outfit."
    )

    assert evidence.source == "custom_orders.txt"


def test_chat_response():
    response = ChatResponse(
        conversation_id="conversation-123",
        answer="You can select a design or describe your outfit.",
        answerable=True,
        sources=["custom_orders.txt"],
        evidence=[
            {
                "source": "custom_orders.txt",
                "quote": "Customers can select a sample outfit."
            }
        ]
    )

    assert response.answerable is True
    assert len(response.evidence) == 1


def test_message_response():
    message = MessageResponse(
        message_id=1,
        conversation_id="conversation-123",
        role="user",
        content="Hello HELIX!",
        created_at="2026-11-26T08:00:00+00:00"
    )

    assert message.role == "user"


def test_conversation_history_response():
    response = ConversationHistoryResponse(
        conversation_id="conversation-123",
        messages=[]
    )

    assert response.messages == []


def test_document_upload_response():
    response = DocumentUploadResponse(
        filename="custom_orders.txt",
        file_type="txt",
        chunks_created=2,
        chunks_stored=2,
        characters_processed=450
    )

    assert response.chunks_stored == 2


def test_health_response():
    response = HealthResponse(
        status="healthy",
        application="HELIX AI Business Assistant"
    )

    assert response.status == "healthy"
