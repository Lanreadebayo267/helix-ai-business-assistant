import os
import secrets
import tempfile
import logging
from pathlib import Path

from dotenv import load_dotenv
logger = logging.getLogger(__name__)
from fastapi import (
    FastAPI,
    File,
    Header,
    HTTPException,
    Request,
    UploadFile,
)

from backend.schemas.api_schemas import (
    ChatRequest,
    ChatResponse,
    ConversationCreateResponse,
    ConversationHistoryResponse,
    DocumentUploadResponse,
    HealthResponse,
)

load_dotenv()

MAX_UPLOAD_SIZE = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}


def create_app(
    conversation_service=None,
    conversation_manager=None,
    ingestion_service=None,
    vector_store=None,
    admin_token=None,
    lifespan=None,
):
    app = FastAPI(
        title="HELIX AI Business Assistant",
        description="An AI-powered business assistant for StyleJenich Fashion.",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.state.conversation_service = conversation_service
    app.state.conversation_manager = conversation_manager
    app.state.ingestion_service = ingestion_service
    app.state.vector_store = vector_store

    app.state.admin_token = (
        admin_token
        if admin_token is not None
        else os.getenv("HELIX_ADMIN_TOKEN")
    )

    def verify_admin_token(token: str | None, request: Request):
        """Validate the admin token for protected endpoints."""

        configured_token = request.app.state.admin_token

        if not configured_token:
            raise HTTPException(
                status_code=503,
                detail="Admin authentication is not configured.",
            )

        if (
            not token
            or not secrets.compare_digest(token, configured_token)
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid or missing admin credentials.",
            )

    @app.get(
        "/api/v1/health",
        response_model=HealthResponse,
        tags=["System"],
    )
    def health_check():
        return {
            "status": "healthy",
            "application": "HELIX AI Business Assistant",
        }

    @app.post(
        "/api/v1/conversations",
        response_model=ConversationCreateResponse,
        status_code=201,
        tags=["Conversations"],
    )
    def create_conversation(request: Request):
        service = request.app.state.conversation_service

        if service is None:
            raise HTTPException(
                status_code=503,
                detail="Conversation service is unavailable.",
            )

        return service.start_conversation()

    @app.post(
        "/api/v1/chat",
        response_model=ChatResponse,
        tags=["Chat"],
    )
    def send_chat_message(payload: ChatRequest, request: Request):
        service = request.app.state.conversation_service

        if service is None:
            raise HTTPException(
                status_code=503,
                detail="Conversation service is unavailable.",
            )

        try:
            return service.send_message(
                conversation_id=payload.conversation_id,
                message=payload.message,
            )
        except ValueError as error:
            raise HTTPException(
                status_code=404,
                detail=str(error),
            )
        except Exception as error:
            logger.exception(
                "Chat request failed for conversation %s",
                payload.conversation_id,
            )

            raise HTTPException(
                status_code=502,
                detail="HELIX could not generate a response. Please try again.",
            ) from error

    @app.get(
        "/api/v1/conversations/{conversation_id}/messages",
        response_model=ConversationHistoryResponse,
        tags=["Conversations"],
    )
    def get_conversation_history(
        conversation_id: str,
        request: Request,
    ):
        manager = request.app.state.conversation_manager

        if manager is None:
            raise HTTPException(
                status_code=503,
                detail="Conversation service is unavailable.",
            )

        try:
            messages = manager.get_messages(conversation_id)

            return {
                "conversation_id": conversation_id,
                "messages": messages,
            }
        except ValueError as error:
            raise HTTPException(
                status_code=404,
                detail=str(error),
            )

    # ADMIN: LIST DOCUMENTS

    @app.get(
        "/api/v1/admin/documents",
        tags=["Admin"],
    )
    def list_documents(
        request: Request,
        admin_token_header: str | None = Header(
            default=None,
            alias="X-Admin-Token",
        ),
    ):
        verify_admin_token(admin_token_header, request)

        store = request.app.state.vector_store

        if store is None:
            raise HTTPException(
                status_code=503,
                detail="Document storage service is unavailable.",
            )

        documents = store.list_documents()

        return {
            "documents": documents,
            "total_documents": len(documents),
            "total_chunks": store.count_documents(),
        }

    # ADMIN: UPLOAD DOCUMENT

    @app.post(
        "/api/v1/admin/documents",
        response_model=DocumentUploadResponse,
        tags=["Admin"],
    )
    async def upload_document(
        request: Request,
        file: UploadFile = File(...),
        admin_token_header: str | None = Header(
            default=None,
            alias="X-Admin-Token",
        ),
    ):
        verify_admin_token(admin_token_header, request)

        ingestion = request.app.state.ingestion_service

        if ingestion is None:
            raise HTTPException(
                status_code=503,
                detail="Document ingestion service is unavailable.",
            )

        original_filename = file.filename or ""
        safe_filename = (
            original_filename.replace("\\", "/").split("/")[-1]
        )
        extension = Path(safe_filename).suffix.lower()

        if not safe_filename or extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only PDF, TXT, and DOCX files are supported.",
            )

        try:
            content = await file.read(MAX_UPLOAD_SIZE + 1)

            if not content:
                raise HTTPException(
                    status_code=400,
                    detail="The uploaded file is empty.",
                )

            if len(content) > MAX_UPLOAD_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="The maximum upload size is 10 MB.",
                )

            with tempfile.TemporaryDirectory() as temp_directory:
                temporary_path = (
                    Path(temp_directory) / safe_filename
                )
                temporary_path.write_bytes(content)

                result = ingestion.ingest_document(temporary_path)

            return {
                "filename": result["source"],
                "file_type": result["file_type"],
                "chunks_created": result["chunks_created"],
                "chunks_stored": result["chunks_stored"],
                "characters_processed": result["characters_processed"],
            }

        except HTTPException:
            raise
        except Exception as error:
            raise HTTPException(
                status_code=400,
                detail=(
                    "The document could not be processed. "
                    "Check that the file is valid."
                ),
            ) from error
        finally:
            await file.close()

    # ADMIN: DELETE DOCUMENT

    @app.delete(
        "/api/v1/admin/documents/{filename}",
        tags=["Admin"],
    )
    def delete_document(
        filename: str,
        request: Request,
        admin_token_header: str | None = Header(
            default=None,
            alias="X-Admin-Token",
        ),
    ):
        verify_admin_token(admin_token_header, request)

        store = request.app.state.vector_store

        if store is None:
            raise HTTPException(
                status_code=503,
                detail="Document storage service is unavailable.",
            )

        safe_filename = Path(filename).name

        if (
            not safe_filename
            or safe_filename != filename
            or safe_filename in {".", ".."}
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid document filename.",
            )

        try:
            deleted_count = store.delete_document(safe_filename)
        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error),
            ) from error

        if deleted_count == 0:
            raise HTTPException(
                status_code=404,
                detail="Document not found.",
            )

        return {
            "filename": safe_filename,
            "chunks_deleted": deleted_count,
            "message": "Document and its stored chunks were deleted successfully.",
        }

    return app


app = create_app()
