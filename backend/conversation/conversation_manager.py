
import sqlite3
import uuid

from datetime import datetime, timezone
from pathlib import Path


class ConversationManager:
    """Manages persistent customer conversations using SQLite."""

    def __init__(self, database_path="data/helix_conversations.db"):
        self.database_path = Path(database_path)

        # Create the database directory if it does not exist.
        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._initialize_database()

    def _connect(self):
        """Create a database connection."""
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_database(self):
        """Create the required database tables."""
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    conversation_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,

                    FOREIGN KEY (conversation_id)
                    REFERENCES conversations(conversation_id)
                    ON DELETE CASCADE
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_messages_conversation
                ON messages(conversation_id, message_id)
            """)

    def create_conversation(self):
        """Create a conversation and return its unique ID."""
        conversation_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO conversations (
                    conversation_id,
                    created_at
                )
                VALUES (?, ?)
                """,
                (conversation_id, created_at)
            )

        return {
            "conversation_id": conversation_id,
            "created_at": created_at
        }

    def add_message(self, conversation_id, role, content):
        """Save a customer or assistant message."""
        if role not in ("user", "assistant"):
            raise ValueError(
                "Role must be either 'user' or 'assistant'."
            )

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")

        created_at = datetime.now(timezone.utc).isoformat()

        with self._connect() as connection:
            conversation = connection.execute(
                """
                SELECT conversation_id
                FROM conversations
                WHERE conversation_id = ?
                """,
                (conversation_id,)
            ).fetchone()

            if conversation is None:
                raise ValueError("Conversation does not exist.")

            cursor = connection.execute(
                """
                INSERT INTO messages (
                    conversation_id,
                    role,
                    content,
                    created_at
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    conversation_id,
                    role,
                    content.strip(),
                    created_at
                )
            )

            message_id = cursor.lastrowid

        return {
            "message_id": message_id,
            "conversation_id": conversation_id,
            "role": role,
            "content": content.strip(),
            "created_at": created_at
        }

    def get_messages(self, conversation_id, limit=None):
        """Retrieve messages in chronological order."""
        if limit is not None and limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        with self._connect() as connection:
            conversation = connection.execute(
                """
                SELECT conversation_id
                FROM conversations
                WHERE conversation_id = ?
                """,
                (conversation_id,)
            ).fetchone()

            if conversation is None:
                raise ValueError("Conversation does not exist.")

            query = """
                SELECT message_id, conversation_id,
                       role, content, created_at
                FROM messages
                WHERE conversation_id = ?
                ORDER BY message_id DESC
            """

            parameters = [conversation_id]

            if limit is not None:
                query += " LIMIT ?"
                parameters.append(limit)

            rows = connection.execute(
                query,
                parameters
            ).fetchall()

        # Reverse results so the oldest message appears first.
        return [
            dict(row)
            for row in reversed(rows)
        ]

    def get_recent_history(self, conversation_id, limit=6):
        """Return recent messages in the format expected by RAG."""
        messages = self.get_messages(
            conversation_id,
            limit=limit
        )

        return [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in messages
        ]
