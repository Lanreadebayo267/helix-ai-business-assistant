import os

from dotenv import load_dotenv

from backend.conversation.conversation_manager import ConversationManager
from backend.conversation.conversation_service import ConversationService
from backend.embeddings.embedding_service import EmbeddingService
from backend.ingestion.ingestion_service import IngestionService
from backend.llm.gemini_service import GeminiService
from backend.retrieval.rag_service import RAGService
from backend.retrieval.retriever import Retriever
from backend.vectorstore.chroma_store import ChromaVectorStore


def create_services() -> dict:
    """
    Initialize and connect all production application services.
    """

    load_dotenv()

    chroma_path = os.getenv(
        "HELIX_CHROMA_PATH",
        "chroma_db/stylejenich"
    )

    database_path = os.getenv(
        "HELIX_DATABASE_PATH",
        "data/helix_conversations.db"
    )

    embedding_service = EmbeddingService()

    vector_store = ChromaVectorStore(
        persist_directory=chroma_path,
        embedding_service=embedding_service
    )

    retriever = Retriever(
        vector_store=vector_store,
        top_k=3
    )

    gemini_service = GeminiService()

    rag_service = RAGService(
        retriever=retriever,
        gemini_service=gemini_service
    )

    conversation_manager = ConversationManager(
        database_path=database_path
    )

    conversation_service = ConversationService(
        conversation_manager=conversation_manager,
        rag_service=rag_service
    )

    ingestion_service = IngestionService(
        vector_store=vector_store
    )

    return {
        "embedding_service": embedding_service,
        "vector_store": vector_store,
        "retriever": retriever,
        "gemini_service": gemini_service,
        "rag_service": rag_service,
        "conversation_manager": conversation_manager,
        "conversation_service": conversation_service,
        "ingestion_service": ingestion_service,
    }
