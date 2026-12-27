# HELIX AI Business Assistant

HELIX is an AI-powered business assistant built for **StyleJenich Fashion**. It uses Retrieval-Augmented Generation (RAG) to answer customer questions using verified information from the business knowledge base.

The project includes a FastAPI backend, a React-based customer chat embedded in the StyleJenich Fashion website, Google's Gemini API, sentence embeddings, semantic vector retrieval, and persistent conversation history.

## Live Application

- **Customer website:** https://stylejenich-fashion.vercel.app
- **Backend API:** https://helix-ai-business-assistant.onrender.com
- **API health check:** https://helix-ai-business-assistant.onrender.com/api/v1/health
- **API documentation:** https://helix-ai-business-assistant.onrender.com/docs

The StyleJenich website proxies `/api/*` requests to the deployed HELIX backend. The customer-facing HELIX chat is integrated into the website.

## Features

### Customer experience
- Embedded customer chat on the StyleJenich Fashion website.
- Answers grounded in retrieved StyleJenich business documents.
- Source attribution and supporting evidence in API responses.
- Conversation context for follow-up questions.
- Persistent conversation history across requests.
- Safe fallback when the knowledge base does not contain a reliable answer.

### Knowledge-base administration
- Protected administrator endpoints using an `X-Admin-Token` header.
- Upload PDF, TXT, and DOCX documents (maximum 10 MB).
- Text extraction, chunking, and embedding generation.
- Semantic vector storage and retrieval.
- List documents and stored chunk counts.
- Delete documents and their associated chunks.

### AI and retrieval
- Google Gemini for response generation.
- FastEmbed sentence embeddings (384-dimensional vectors).
- Retrieval-Augmented Generation pipeline.
- Top-3 semantic retrieval.
- Evidence-aware answer generation and source attribution.
- Conversation history supplied as context for follow-up questions.

## Production Architecture

| Component | Production technology |
|---|---|
| Customer website | React, TypeScript, Vite |
| Backend API | FastAPI |
| Language model | Google Gemini |
| Embeddings | FastEmbed, 384 dimensions |
| Vector database | Supabase PostgreSQL with pgvector |
| Conversation storage | Supabase PostgreSQL |
| Hosting | Vercel (website), Render (API), Supabase (database) |
| Automated tests | pytest |

The application also retains local development storage adapters using ChromaDB and SQLite. Production is configured with `HELIX_STORAGE_BACKEND=postgres`; uploaded knowledge chunks and conversation records are stored in Supabase PostgreSQL rather than the ephemeral Render filesystem.

## Repository Structure

```text
helix-ai-business-assistant/
├── backend/
│   ├── api/
│   ├── conversation/
│   ├── embeddings/
│   ├── ingestion/
│   ├── llm/
│   ├── retrieval/
│   ├── schemas/
│   ├── tests/
│   └── vectorstore/
├── docs/
│   ├── embedding_experiments.md
│   └── retrieval_baseline.md
├── frontend/
├── knowledge_base/
│   └── documents/
├── scripts/
├── .env.example
├── render.yaml
├── requirements.txt
└── README.md
```

## Local Setup

### Requirements
- Python 3.12
- Git
- A Google Gemini API key
- Visual Studio Code (recommended)

### 1. Clone and enter the repository

```powershell
git clone https://github.com/Lanreadebayo267/helix-ai-business-assistant.git
cd helix-ai-business-assistant
```

### 2. Create and activate a virtual environment

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Set the Gemini API key and a strong administrator token in `.env`. For local development, use `HELIX_STORAGE_BACKEND=local`. To use PostgreSQL, set `HELIX_STORAGE_BACKEND=postgres` and provide a PostgreSQL connection string in `HELIX_DATABASE_URL`.

Never commit `.env` or publish API keys, database credentials, or administrator tokens.

### 5. Ingest the local knowledge base

With the local storage backend selected, run:

```powershell
python scripts/ingest_knowledge_base.py
```

The script processes supported files in `knowledge_base/documents/`, creates chunks and embeddings, and stores them in the configured local vector store.

For a deployed instance, an administrator can upload documents through the protected API endpoint instead.

### 6. Start the API

```powershell
uvicorn backend.api.server:app --reload --host 127.0.0.1 --port 8000
```

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/api/v1/health

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/conversations` | Create a conversation |
| POST | `/api/v1/chat` | Send a message and receive an answer |
| GET | `/api/v1/conversations/{conversation_id}/messages` | Retrieve conversation history |
| GET | `/api/v1/admin/documents` | List knowledge-base documents |
| POST | `/api/v1/admin/documents` | Upload a knowledge-base document |
| DELETE | `/api/v1/admin/documents/{filename}` | Delete a document |

Administrator endpoints require the `X-Admin-Token` request header. Uploads use multipart form data with the field name `file`.

## Knowledge Base

The production StyleJenich knowledge base contains five documents:

- `business_overview.txt`
- `contact_information.txt`
- `custom_orders.txt`
- `frequently_asked_questions.txt`
- `streetwear.txt`

The deployed admin listing has been verified with **5 documents and 9 stored chunks**.

## Testing

Run the backend test suite:

```powershell
python -m pytest
```

The current project test run completed with **115 passing tests**. Run the command against your current checkout to reproduce the result.

## Deployment

### Backend — Render
The FastAPI application is deployed from this repository using:

```bash
uvicorn backend.api.server:app --host 0.0.0.0 --port $PORT
```

Configure these environment variables in Render:
- `HELIX_STORAGE_BACKEND=postgres`
- `HELIX_DATABASE_URL` — Supabase PostgreSQL connection string
- `HELIX_AI_KEY` — Gemini API key
- `HELIX_ADMIN_TOKEN` — strong administrator secret
- `GEMINI_MODEL` — supported Gemini model

### Database — Supabase
Supabase PostgreSQL stores conversations, messages, and knowledge chunks. The pgvector extension provides semantic vector search through the `match_knowledge_chunks` database function.

### Website — Vercel
The StyleJenich Fashion website is deployed at https://stylejenich-fashion.vercel.app. Its Vercel rewrite forwards `/api/*` requests to the Render backend.

## Security
- Keep credentials in environment variables.
- Do not commit `.env` files or expose secrets.
- Use a strong, private administrator token.
- Restrict uploads to PDF, TXT, and DOCX; enforce the 10 MB upload limit.
- Use a secured PostgreSQL connection string and keep it private.

## Author

**Olanrewaju Adebayo**

GitHub: https://github.com/Lanreadebayo267
