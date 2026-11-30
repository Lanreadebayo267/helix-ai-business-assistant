
# HELIX AI Business Assistant

HELIX is an AI-powered business assistant developed for **StyleJenich Fashion**. It uses Retrieval-Augmented Generation (RAG) to answer customer questions using information from the business knowledge base.

The project combines a FastAPI backend, a Streamlit interface, Google's Gemini API, Sentence Transformers embeddings, ChromaDB vector storage, and SQLite conversation history.

## Features

### Customer experience
- Interactive customer chat interface.
- Answers grounded in retrieved StyleJenich business documents.
- Source attribution and supporting evidence for responses.
- Persistent conversation history.
- Support for questions about products, custom orders, measurements, and business services.

### Knowledge-base management
- Administrator authentication using a protected admin token.
- Upload PDF, TXT, and DOCX documents.
- Maximum upload size of 10 MB.
- Extract and process document text.
- Split documents into chunks and generate embeddings.
- Store and retrieve document chunks using ChromaDB.
- List uploaded documents and their stored chunks.
- Delete documents and their associated chunks.

### AI and retrieval
- Google Gemini API for response generation.
- Sentence Transformers for text embeddings.
- ChromaDB for semantic similarity search.
- RAG pipeline that supplies retrieved business information to the language model.
- Conversation context to support follow-up questions.

## Technology Stack

| Component | Technology |
|---|---|
| Backend API | FastAPI |
| Frontend | Streamlit |
| Language | Python |
| LLM | Google Gemini |
| Embedding model | all-MiniLM-L6-v2 |
| Vector database | ChromaDB |
| Conversation storage | SQLite |
| PDF processing | pypdf |
| DOCX processing | python-docx |
| API communication | HTTPX |
| Testing | pytest |

## Project Structure

```text
helix-ai-business-assistant/
│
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
│
├── frontend/
│   └── app.py
│
├── knowledge_base/
│   └── documents/
│
├── docs/
│   ├── embedding_experiments.md
│   └── retrieval_baseline.md
│
├── scripts/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Prerequisites

- Python 3.12 recommended.
- Git.
- A Google Gemini API key.
- Visual Studio Code (recommended).

### 2. Clone the repository

```powershell
git clone https://github.com/Lanreadebayo267/helix-ai-business-assistant.git

cd helix-ai-business-assistant
```

### 3. Create and activate a virtual environment

```powershell
py -3.12 -m venv .venv

Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 5. Configure environment variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the following values:

```env
HELIX_AI_KEY=your_google_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
APP_ENV=development
HELIX_ADMIN_TOKEN=your_secure_admin_token
```

Replace the placeholder values with your own credentials.

**Important:** Never commit `.env` or expose API keys and administrator tokens publicly. The `.env` file is excluded through `.gitignore`.

### 6. Ingest the knowledge base

Run the ingestion script from the project root:

```powershell
python scripts/ingest_knowledge_base.py
```

This processes supported documents in `knowledge_base/documents/`, generates embeddings, and stores document chunks in ChromaDB.

The current ingestion script expects at least five supported documents.

### 7. Start the FastAPI backend

Open a terminal and run:

```powershell
uvicorn backend.api.server:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/v1/health

### 8. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

```powershell
.\.venv\Scripts\Activate.ps1

streamlit run frontend/app.py
```

The Streamlit interface will open in your browser.

By default, the frontend connects to the backend at `http://127.0.0.1:8000`. You can override this using the `HELIX_API_BASE_URL` environment variable.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/conversations` | Create a conversation |
| POST | `/api/v1/chat` | Send a chat message |
| GET | `/api/v1/conversations/{conversation_id}/messages` | Retrieve conversation history |
| GET | `/api/v1/admin/documents` | List knowledge-base documents |
| POST | `/api/v1/admin/documents` | Upload a document |
| DELETE | `/api/v1/admin/documents/{filename}` | Delete a document |

Administrator endpoints require the `X-Admin-Token` HTTP header.

## Testing

Run the automated backend test suite:

```powershell
pytest backend/tests/ -v
```

The project has previously passed **113 automated tests**. Run the command above against your current checkout to verify its status.

## Data Storage

HELIX uses persistent local storage:

- **ChromaDB:** `chroma_db/stylejenich`
- **SQLite:** `data/helix_conversations.db`

These directories contain application data and are excluded from Git.

For production deployment, both storage locations must be backed by persistent storage. An ephemeral deployment filesystem can cause uploaded knowledge-base documents and conversation history to be lost when an instance restarts or is replaced.

## Documentation and Experiments

Additional technical documentation is available in the `docs/` directory:

- `embedding_experiments.md` — embedding model and chunking experiments.
- `retrieval_baseline.md` — initial retrieval evaluation and benchmark results.

## Security Notes

- Keep API credentials and admin tokens in environment variables.
- Do not commit `.env` files.
- Protect administrator endpoints with a strong secret token.
- Only PDF, TXT, and DOCX uploads are accepted.
- Uploaded documents are limited to 10 MB.

## Project Status

HELIX has a working local implementation with customer chat, administrator document management, document ingestion, semantic retrieval, Gemini integration, conversation persistence, and automated tests.

Production deployment, persistent hosting configuration, and the final project demonstration remain separate completion tasks.

## Author

**Olanrewaju Adebayo**

GitHub: [@Lanreadebayo267](https://github.com/Lanreadebayo267)