
from pydantic import BaseModel, Field


class ConversationCreateResponse(BaseModel):
    conversation_id: str
    created_at: str


class ChatRequest(BaseModel):
    conversation_id: str = Field(
        min_length=1,
        max_length=100
    )
    message: str = Field(
        min_length=1,
        max_length=4000
    )


class EvidenceItem(BaseModel):
    source: str
    quote: str


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    answerable: bool
    sources: list[str]
    evidence: list[EvidenceItem]


class MessageResponse(BaseModel):
    message_id: int
    conversation_id: str
    role: str
    content: str
    created_at: str


class ConversationHistoryResponse(BaseModel):
    conversation_id: str
    messages: list[MessageResponse]


class DocumentUploadResponse(BaseModel):
    filename: str
    file_type: str
    chunks_created: int
    chunks_stored: int
    characters_processed: int


class HealthResponse(BaseModel):
    status: str
    application: str
