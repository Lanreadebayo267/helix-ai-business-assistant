import backend.api.service_factory as service_factory


def install_fake_services(monkeypatch):
    captured = {}

    class FakeEmbeddingService:
        pass

    class FakeVectorStore:
        def __init__(self, persist_directory, embedding_service):
            captured["chroma_path"] = persist_directory

    class FakeRetriever:
        def __init__(self, vector_store, top_k):
            pass

    class FakeGeminiService:
        pass

    class FakeRAGService:
        def __init__(self, retriever, gemini_service):
            pass

    class FakeConversationManager:
        def __init__(self, database_path):
            captured["database_path"] = database_path

    class FakeConversationService:
        def __init__(self, conversation_manager, rag_service):
            pass

    class FakeIngestionService:
        def __init__(self, vector_store):
            pass

    monkeypatch.setattr(
        service_factory, "load_dotenv", lambda: None
    )
    monkeypatch.setattr(
        service_factory, "EmbeddingService", FakeEmbeddingService
    )
    monkeypatch.setattr(
        service_factory, "ChromaVectorStore", FakeVectorStore
    )
    monkeypatch.setattr(
        service_factory, "Retriever", FakeRetriever
    )
    monkeypatch.setattr(
        service_factory, "GeminiService", FakeGeminiService
    )
    monkeypatch.setattr(
        service_factory, "RAGService", FakeRAGService
    )
    monkeypatch.setattr(
        service_factory, "ConversationManager", FakeConversationManager
    )
    monkeypatch.setattr(
        service_factory, "ConversationService", FakeConversationService
    )
    monkeypatch.setattr(
        service_factory, "IngestionService", FakeIngestionService
    )

    return captured


def test_create_services_uses_environment_storage_paths(monkeypatch):
    captured = install_fake_services(monkeypatch)

    monkeypatch.setenv("HELIX_CHROMA_PATH", "custom/chroma")
    monkeypatch.setenv("HELIX_DATABASE_PATH", "custom/conversations.db")

    service_factory.create_services()

    assert captured["chroma_path"] == "custom/chroma"
    assert captured["database_path"] == "custom/conversations.db"


def test_create_services_uses_default_storage_paths(monkeypatch):
    captured = install_fake_services(monkeypatch)

    monkeypatch.delenv("HELIX_CHROMA_PATH", raising=False)
    monkeypatch.delenv("HELIX_DATABASE_PATH", raising=False)

    service_factory.create_services()

    assert captured["chroma_path"] == "chroma_db/stylejenich"
    assert captured["database_path"] == "data/helix_conversations.db"
