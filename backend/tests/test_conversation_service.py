
import pytest

from backend.conversation.conversation_manager import ConversationManager
from backend.conversation.conversation_service import ConversationService


class FakeRAGService:
    """Simulates RAG responses without making real Gemini API calls."""

    def __init__(self):
        self.questions = []
        self.should_fail = False

    def answer_question(self, question, conversation_history=None):
        if self.should_fail:
            raise RuntimeError("Simulated RAG failure.")

        self.questions.append({
            "question": question,
            "history": conversation_history or []
        })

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
def setup_service(tmp_path):
    database_path = tmp_path / "test_conversations.db"

    manager = ConversationManager(database_path)
    rag = FakeRAGService()

    service = ConversationService(
        conversation_manager=manager,
        rag_service=rag
    )

    return service, manager, rag


def test_start_conversation(setup_service):
    service, manager, rag = setup_service

    conversation = service.start_conversation()

    assert conversation["conversation_id"]
    assert conversation["created_at"]


def test_send_message_returns_rag_response(setup_service):
    service, manager, rag = setup_service

    conversation = service.start_conversation()
    conversation_id = conversation["conversation_id"]

    result = service.send_message(
        conversation_id,
        "How can I order a custom outfit?"
    )

    assert result["conversation_id"] == conversation_id
    assert result["answer"] == (
        "HELIX response to: How can I order a custom outfit?"
    )
    assert result["answerable"] is True
    assert result["sources"] == ["custom_orders.txt"]
    assert len(result["evidence"]) == 1


def test_saves_customer_and_assistant_messages(setup_service):
    service, manager, rag = setup_service

    conversation = service.start_conversation()
    conversation_id = conversation["conversation_id"]

    service.send_message(
        conversation_id,
        "How can I order a custom outfit?"
    )

    messages = manager.get_messages(conversation_id)

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"


def test_passes_previous_history_to_rag(setup_service):
    service, manager, rag = setup_service

    conversation = service.start_conversation()
    conversation_id = conversation["conversation_id"]

    service.send_message(
        conversation_id,
        "How can I order a custom outfit?"
    )

    service.send_message(
        conversation_id,
        "Can I provide my own measurements?"
    )

    second_request = rag.questions[1]

    assert second_request["question"] == (
        "Can I provide my own measurements?"
    )

    assert len(second_request["history"]) == 2
    assert second_request["history"][0]["role"] == "user"
    assert second_request["history"][1]["role"] == "assistant"


def test_conversations_do_not_share_history(setup_service):
    service, manager, rag = setup_service

    first = service.start_conversation()
    second = service.start_conversation()

    service.send_message(
        first["conversation_id"],
        "First customer's question"
    )

    service.send_message(
        second["conversation_id"],
        "Second customer's question"
    )

    second_request = rag.questions[1]

    assert second_request["history"] == []


def test_rejects_empty_message(setup_service):
    service, manager, rag = setup_service

    conversation = service.start_conversation()

    with pytest.raises(ValueError):
        service.send_message(
            conversation["conversation_id"],
            "   "
        )

    assert len(rag.questions) == 0


def test_does_not_save_messages_when_rag_fails(setup_service):
    service, manager, rag = setup_service

    conversation = service.start_conversation()
    conversation_id = conversation["conversation_id"]

    rag.should_fail = True

    with pytest.raises(RuntimeError):
        service.send_message(
            conversation_id,
            "How can I order a custom outfit?"
        )

    assert manager.get_messages(conversation_id) == []


def test_rejects_nonexistent_conversation(setup_service):
    service, manager, rag = setup_service

    with pytest.raises(ValueError):
        service.send_message(
            "nonexistent-conversation",
            "Hello"
        )

    assert len(rag.questions) == 0


def test_strips_message_whitespace(setup_service):
    service, manager, rag = setup_service

    conversation = service.start_conversation()
    conversation_id = conversation["conversation_id"]

    result = service.send_message(
        conversation_id,
        "  Hello HELIX!  "
    )

    assert rag.questions[0]["question"] == "Hello HELIX!"
    assert result["answer"] == "HELIX response to: Hello HELIX!"

def test_repeated_custom_order_question_preserves_conversation_history(
    setup_service
):
    service, manager, rag = setup_service

    conversation = service.start_conversation()
    conversation_id = conversation["conversation_id"]

    # First customer question
    first_result = service.send_message(
        conversation_id,
        "I would like to make a custom order"
    )

    # Follow-up question in the same conversation
    second_result = service.send_message(
        conversation_id,
        "How can I make a custom order?"
    )

    # Both requests should succeed.
    assert first_result["answerable"] is True
    assert second_result["answerable"] is True

    # Both requests must belong to the same conversation.
    assert first_result["conversation_id"] == conversation_id
    assert second_result["conversation_id"] == conversation_id

    # The second request must receive the first exchange as history.
    second_request = rag.questions[1]

    assert second_request["question"] == (
        "How can I make a custom order?"
    )

    assert len(second_request["history"]) == 2

    assert second_request["history"][0] == {
        "role": "user",
        "content": "I would like to make a custom order"
    }

    assert second_request["history"][1] == {
        "role": "assistant",
        "content": (
            "HELIX response to: I would like to make a custom order"
        )
    }

    # Both exchanges must be saved in the database.
    messages = manager.get_messages(conversation_id)

    assert len(messages) == 4
    assert [message["role"] for message in messages] == [
        "user",
        "assistant",
        "user",
        "assistant"
    ]