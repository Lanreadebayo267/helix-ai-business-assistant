
import pytest

from backend.conversation.conversation_manager import ConversationManager


@pytest.fixture
def manager(tmp_path):
    database_path = tmp_path / "test_conversations.db"
    return ConversationManager(database_path=database_path)


def test_create_conversation(manager):
    conversation = manager.create_conversation()

    assert conversation["conversation_id"]
    assert conversation["created_at"]


def test_conversations_have_unique_ids(manager):
    first = manager.create_conversation()
    second = manager.create_conversation()

    assert first["conversation_id"] != second["conversation_id"]


def test_add_and_retrieve_message(manager):
    conversation = manager.create_conversation()
    conversation_id = conversation["conversation_id"]

    manager.add_message(
        conversation_id,
        "user",
        "How can I order a custom outfit?"
    )

    messages = manager.get_messages(conversation_id)

    assert len(messages) == 1
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "How can I order a custom outfit?"


def test_add_assistant_message(manager):
    conversation = manager.create_conversation()
    conversation_id = conversation["conversation_id"]

    manager.add_message(
        conversation_id,
        "assistant",
        "You can select a design or describe your preferred outfit."
    )

    messages = manager.get_messages(conversation_id)

    assert messages[0]["role"] == "assistant"


def test_preserves_message_order(manager):
    conversation = manager.create_conversation()
    conversation_id = conversation["conversation_id"]

    manager.add_message(conversation_id, "user", "Hello")
    manager.add_message(conversation_id, "assistant", "Hello! How can I help?")
    manager.add_message(conversation_id, "user", "Tell me about custom orders.")

    messages = manager.get_messages(conversation_id)

    assert [message["role"] for message in messages] == [
        "user",
        "assistant",
        "user"
    ]


def test_conversations_are_isolated(manager):
    first = manager.create_conversation()
    second = manager.create_conversation()

    manager.add_message(
        first["conversation_id"],
        "user",
        "First customer message"
    )

    manager.add_message(
        second["conversation_id"],
        "user",
        "Second customer message"
    )

    first_messages = manager.get_messages(first["conversation_id"])
    second_messages = manager.get_messages(second["conversation_id"])

    assert len(first_messages) == 1
    assert len(second_messages) == 1

    assert first_messages[0]["content"] == "First customer message"
    assert second_messages[0]["content"] == "Second customer message"


def test_rejects_invalid_role(manager):
    conversation = manager.create_conversation()

    with pytest.raises(ValueError):
        manager.add_message(
            conversation["conversation_id"],
            "admin",
            "Invalid role"
        )


def test_rejects_empty_message(manager):
    conversation = manager.create_conversation()

    with pytest.raises(ValueError):
        manager.add_message(
            conversation["conversation_id"],
            "user",
            "   "
        )


def test_rejects_nonexistent_conversation(manager):
    with pytest.raises(ValueError):
        manager.add_message(
            "invalid-conversation-id",
            "user",
            "Hello"
        )


def test_retrieves_recent_history(manager):
    conversation = manager.create_conversation()
    conversation_id = conversation["conversation_id"]

    manager.add_message(conversation_id, "user", "Message 1")
    manager.add_message(conversation_id, "assistant", "Message 2")
    manager.add_message(conversation_id, "user", "Message 3")

    history = manager.get_recent_history(conversation_id, limit=2)

    assert len(history) == 2
    assert history[0] == {
        "role": "assistant",
        "content": "Message 2"
    }
    assert history[1] == {
        "role": "user",
        "content": "Message 3"
    }


def test_limits_retrieved_messages(manager):
    conversation = manager.create_conversation()
    conversation_id = conversation["conversation_id"]

    for number in range(5):
        manager.add_message(
            conversation_id,
            "user",
            f"Message {number}"
        )

    messages = manager.get_messages(conversation_id, limit=2)

    assert len(messages) == 2
    assert messages[0]["content"] == "Message 3"
    assert messages[1]["content"] == "Message 4"


def test_rejects_invalid_message_limit(manager):
    conversation = manager.create_conversation()

    with pytest.raises(ValueError):
        manager.get_messages(
            conversation["conversation_id"],
            limit=0
        )


def test_database_persists_between_instances(tmp_path):
    database_path = tmp_path / "persistent.db"

    first_manager = ConversationManager(database_path)
    conversation = first_manager.create_conversation()
    conversation_id = conversation["conversation_id"]

    first_manager.add_message(
        conversation_id,
        "user",
        "Does StyleJenich make custom outfits?"
    )

    second_manager = ConversationManager(database_path)
    messages = second_manager.get_messages(conversation_id)

    assert len(messages) == 1
    assert messages[0]["content"] == (
        "Does StyleJenich make custom outfits?"
    )
