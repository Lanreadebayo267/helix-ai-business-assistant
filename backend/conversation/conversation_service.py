
from backend.conversation.conversation_manager import ConversationManager
from backend.retrieval.rag_service import RAGService


class ConversationService:
    """Connects conversation history with the RAG service."""

    def __init__(
        self,
        conversation_manager: ConversationManager,
        rag_service: RAGService
    ):
        self.conversation_manager = conversation_manager
        self.rag_service = rag_service

    def start_conversation(self):
        """Create and return a new customer conversation."""
        return self.conversation_manager.create_conversation()

    def send_message(self, conversation_id: str, message: str):
        """Process a customer message and save the conversation."""

        if not message or not message.strip():
            raise ValueError("Message cannot be empty.")

        # Retrieve previous conversation history.
        history = self.conversation_manager.get_recent_history(
            conversation_id,
            limit=6
        )

        # Generate an answer using RAG and previous context.
        result = self.rag_service.answer_question(
            question=message.strip(),
            conversation_history=history
        )

        # Save the messages after successful answer generation.
        self.conversation_manager.add_message(
            conversation_id,
            "user",
            message.strip()
        )

        self.conversation_manager.add_message(
            conversation_id,
            "assistant",
            result["answer"]
        )

        return {
            "conversation_id": conversation_id,
            "answer": result["answer"],
            "answerable": result["answerable"],
            "sources": result["sources"],
            "evidence": result["evidence"]
        }
