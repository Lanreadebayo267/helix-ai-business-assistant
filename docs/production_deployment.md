# HELIX AI — Production Deployment and Capstone Verification

**Project:** HELIX AI Business Assistant for StyleJenich Fashion  
**Author:** Olanrewaju Adebayo  
**Verification date:** 27 December 2026

## 1. Production deployment

| Layer | Service | Production address | Verification |
|---|---|---|---|
| Customer website | Vercel | https://stylejenich-fashion.vercel.app | HTTP 200 |
| Backend API | Render | https://helix-ai-business-assistant.onrender.com | Health endpoint reports healthy |
| Database | Supabase PostgreSQL | Private connection | Production document listing verified |

The StyleJenich Fashion Vercel application forwards `/api/*` requests to the Render backend. The production website returned HTTP 200 and the proxied `/api/v1/health` endpoint returned `status: healthy`.

## 2. Production data storage

Production uses Supabase PostgreSQL with pgvector for knowledge chunks and PostgreSQL tables for conversation records. The backend selects this configuration using `HELIX_STORAGE_BACKEND=postgres` and the private `HELIX_DATABASE_URL` environment variable.

The production admin document-list endpoint was queried after ingestion and returned:

| Knowledge-base document | Stored chunks |
|---|---:|
| business_overview.txt | 2 |
| contact_information.txt | 1 |
| custom_orders.txt | 2 |
| frequently_asked_questions.txt | 3 |
| streetwear.txt | 1 |
| **Total** | **9** |

All five document uploads returned HTTP 200. A subsequent authenticated listing independently confirmed **5 documents and 9 chunks**.

No credentials or database connection strings are included in this document.

## 3. Capstone requirement verification

| Requirement | Implementation | Evidence / status |
|---|---|---|
| Administrator document upload | Protected FastAPI endpoint accepts PDF, TXT and DOCX files | Implemented; five production TXT documents uploaded |
| Text extraction and chunking | Ingestion service extracts document text and creates chunks | Upload responses reported 9 chunks created and stored |
| Embedding generation | FastEmbed, 384-dimensional embeddings | Implemented; production ingestion succeeded |
| Vector database | Supabase PostgreSQL with pgvector | Production document listing verified; local live Supabase vector insertion and semantic retrieval integration test passed |
| Retrieval-Augmented Generation | Retriever supplies relevant knowledge chunks to Gemini-backed RAG service | Implemented and exercised in prior HELIX chat tests |
| LLM-generated responses | Google Gemini integration | Implemented and exercised in prior HELIX chat tests |
| Conversation history | PostgreSQL conversation manager and message storage | Local live Supabase conversation create, save, retrieval and recent-history integration test passed; chat follow-up behaviour was tested in the integrated preview |
| Source attribution and evidence | Chat response includes sources and evidence fields | Implemented and verified in prior chat tests |
| Unknown-answer fallback | Evidence-aware fallback when knowledge is insufficient | Verified in prior chat tests; duplicate frontend fallback was corrected |
| Customer-facing integration | HELIX React chat embedded in StyleJenich Fashion website | Merged into the website main branch and production website returned HTTP 200 |
| Automated tests | pytest backend suite | Latest recorded local run: 115 passed |

## 4. Deployment and repository milestones

- Backend PostgreSQL persistence implementation committed and pushed to the HELIX repository.
- Render configured to use Supabase PostgreSQL and deployment reported Live.
- Five StyleJenich knowledge-base documents uploaded to the production service.
- Production document listing confirmed five documents and nine chunks.
- StyleJenich Fashion HELIX integration PR #3 merged into the website repository.
- Vercel reported successful deployment for the merged production commit.
- Production website and proxied HELIX health endpoint both returned HTTP 200.
- README, environment example and Render blueprint updated to describe the PostgreSQL production architecture.

## 5. Known limitations and submission notes

- The production website and health endpoint have been checked. This record does not claim a new end-to-end customer chat test against the production domain after the final merge; the integrated chat flow was exercised in the preview environment before merge.
- The recorded 115-test result is the latest local test run, not a claim that the production host ran pytest.
- The embedding and retrieval experiment reports use a small, manually labelled evaluation set. Their documented limitations should be retained when discussing model quality.
- Render's free service plan may experience cold starts. This is a hosting limitation, not a RAG feature.
- Keep Gemini credentials, the administrator token and the Supabase connection string private.

## 6. Important links

- Customer website: https://stylejenich-fashion.vercel.app
- HELIX backend health: https://helix-ai-business-assistant.onrender.com/api/v1/health
- HELIX API documentation: https://helix-ai-business-assistant.onrender.com/docs
- HELIX source repository: https://github.com/Lanreadebayo267/helix-ai-business-assistant
- StyleJenich Fashion repository: https://github.com/Lanreadebayo267/stylejenich-fashion
