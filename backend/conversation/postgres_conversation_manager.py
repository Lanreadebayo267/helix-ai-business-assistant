from uuid import UUID, uuid4

import psycopg
from psycopg.rows import dict_row


class PostgresConversationManager:
    """Manages conversations and messages using PostgreSQL."""

    VALID_ROLES = {"user", "assistant"}

    def __init__(self, database_url: str):
        if not database_url:
            raise ValueError("A PostgreSQL database URL is required.")

        self.database_url = database_url

    def _connect(self):
        return psycopg.connect(
            self.database_url,
            row_factory=dict_row,
        )

    @staticmethod
    def _validate_conversation_id(conversation_id: str) -> str:
        try:
            return str(UUID(str(conversation_id)))
        except (ValueError, TypeError, AttributeError):
            raise ValueError("Invalid conversation ID.") from None

    def create_conversation(self) -> str:
        """Create a new conversation and return its ID."""

        conversation_id = str(uuid4())

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
    """
    INSERT INTO conversations (conversation_id, created_at)
    VALUES (%s, CURRENT_TIMESTAMP)
    """,
    (conversation_id,),
)

        return conversation_id

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ) -> None:
        """Save a message to an existing conversation."""

        conversation_id = self._validate_conversation_id(conversation_id)

        if role not in self.VALID_ROLES:
            raise ValueError("Role must be 'user' or 'assistant'.")

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT 1
                    FROM conversations
                    WHERE conversation_id = %s
                    """,
                    (conversation_id,),
                )

                if cursor.fetchone() is None:
                    raise ValueError("Conversation does not exist.")

                cursor.execute(
                    """
                    INSERT INTO messages (
                        conversation_id,
                        role,
                        content,
                        created_at
                    )
                    VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
                    """,
                    (conversation_id, role, content.strip()),
                )

    def get_messages(
        self,
        conversation_id: str,
        limit: int = 100,
    ) -> list[dict]:
        """Return conversation messages in chronological order."""

        conversation_id = self._validate_conversation_id(conversation_id)

        if limit <= 0:
            return []

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT role, content, created_at
                    FROM messages
                    WHERE conversation_id = %s
                    ORDER BY message_id ASC
                    LIMIT %s
                    """,
                    (conversation_id, limit),
                )

                return cursor.fetchall()

    def get_recent_history(
        self,
        conversation_id: str,
        limit: int = 6,
    ) -> list[dict]:
        """Return the most recent messages in chronological order."""

        conversation_id = self._validate_conversation_id(conversation_id)

        if limit <= 0:
            return []

        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT role, content, created_at
                    FROM messages
                    WHERE conversation_id = %s
                    ORDER BY message_id DESC
                    LIMIT %s
                    """,
                    (conversation_id, limit),
                )

                messages = cursor.fetchall()

        return list(reversed(messages))