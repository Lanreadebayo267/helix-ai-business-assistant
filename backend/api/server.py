from backend.api.main import create_app
from backend.api.service_factory import create_services


services = create_services()

app = create_app(
    conversation_service=services["conversation_service"],
    conversation_manager=services["conversation_manager"],
    ingestion_service=services["ingestion_service"],
    vector_store=services["vector_store"],
)