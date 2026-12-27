import os

from dotenv import load_dotenv

from backend.conversation.conversation_manager import ConversationManager
from backend.conversation.conversation_service import ConversationService
from backend.conversation.postgres_conversation_manager import (
    PostgresConversationManager,
)
from backend.embeddings.embedding_service import EmbeddingService
from backend.ingestion.ingestion_service import IngestionService
from backend.llm.gemini_service import GeminiService
from backend.retrieval.rag_service import RAGService
from backend.retrieval.retriever import Retriever
from backend.vectorstore.chroma_store import ChromaVectorStore
from backend.vectorstore.postgres_store import PostgresVectorStore


def create_services():
    """Create application services using the configured storage backend."""

    load_dotenv()

    storage_backend = os.getenv(
        "HELIX_STORAGE_BACKEND",
        "local",
    ).strip().lower()

    embedding_service = EmbeddingService()

    if storage_backend == "postgres":
        database_url = os.getenv("HELIX_DATABASE_URL")

        if not database_url:
            raise ValueError(
                "HELIX_DATABASE_URL is required when "
                "HELIX_STORAGE_BACKEND=postgres."
            )

        vector_store = PostgresVectorStore(
            database_url=database_url,
            embedding_service=embedding_service,
        )

        conversation_manager = PostgresConversationManager(
            database_url=database_url,
        )

    elif storage_backend == "local":
        chroma_path = os.getenv(
            "HELIX_CHROMA_PATH",
            "chroma_db/stylejenich",
        )

        database_path = os.getenv(
            "HELIX_DATABASE_PATH",
            "data/helix_conversations.db",
        )

        vector_store = ChromaVectorStore(
            persist_directory=chroma_path,
            embedding_service=embedding_service,
        )

        conversation_manager = ConversationManager(
            database_path=database_path,
        )

    else:
        raise ValueError(
            f"Unsupported HELIX_STORAGE_BACKEND: {storage_backend}. "
            "Use 'local' or 'postgres'."
        )

    retriever = Retriever(
        vector_store=vector_store,
        top_k=3,
    )

    llm_service = GeminiService()

    rag_service = RAGService(
        retriever=retriever,
        gemini_service=llm_service,
    )

    conversation_service = ConversationService(
        conversation_manager=conversation_manager,
        rag_service=rag_service,
    )

    ingestion_service = IngestionService(
        vector_store=vector_store,
    )

    return {
        "embedding_service": embedding_service,
        "vector_store": vector_store,
        "retriever": retriever,
        "llm_service": llm_service,
        "rag_service": rag_service,
        "conversation_manager": conversation_manager,
        "conversation_service": conversation_service,
        "ingestion_service": ingestion_service,
    }