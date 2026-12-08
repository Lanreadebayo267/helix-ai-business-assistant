from contextlib import asynccontextmanager

from backend.api.main import create_app


@asynccontextmanager
async def lifespan(app):
    """Initialize application services during startup."""

    from backend.api.service_factory import create_services

    services = create_services()

    app.state.conversation_service = services["conversation_service"]
    app.state.conversation_manager = services["conversation_manager"]
    app.state.ingestion_service = services["ingestion_service"]
    app.state.vector_store = services["vector_store"]

    yield


app = create_app(lifespan=lifespan)