# PRD.md

Product Requirements Document for the Multi-Document RAG Copilot.

## 1. Product Summary

A chat assistant that answers questions from uploaded documents with citations. Users upload PDF, DOCX, or TXT files, the system ingests them into a vector store, and a chat pane answers questions from the retrieved content. Answers show the source document and page so the user checks the claim.

## 2. User Personas

### Persona 1: Knowledge Worker (Riya)

Riya works in support operations. She handles questions about company policy every day. She uploads the policy PDFs once and asks questions instead of searching files. She wants a direct answer and the exact page to verify.

### Persona 2: Researcher (Arjun)

Arjun reads long research reports. He uploads a set of reports and asks comparison questions across documents. He wants citations that name the source report so he trusts the answer.

### Persona 3: Hiring Manager (Meera)

Meera interviews GenAI candidates. She asks Harsh to walk through the project. She wants to see hybrid retrieval explained, an evaluation suite with scores, and clean repo structure.

### Persona 4: Harsh (builder and demo owner)

Harsh builds the project, runs the evals, and presents it in interviews. He needs working milestones, measurable quality, and a professional repo and Pages site.

## 3. User Stories

| ID | Story |
|---|---|
| US1 | As a knowledge worker, I upload policy PDFs so the system has my content. |
| US2 | As a knowledge worker, I ask a question in plain language so I get an answer without reading files. |
| US3 | As a knowledge worker, I see the source document and page so I verify the answer. |
| US4 | As a researcher, I ask a question that spans several documents so the answer draws from all of them. |
| US5 | As a researcher, I ask about a specific term so exact keyword matches are found, not just similar meaning. |
| US6 | As a hiring manager, I see the architecture explained so I judge the candidate's depth. |
| US7 | As a hiring manager, I see evaluation scores so I judge answer quality, not just that it runs. |
| US8 | As Harsh, I rerun the pipeline after tuning so I compare quality before and after. |

## 4. Functional Requirements

### FR1: Document Upload

The UI accepts PDF, DOCX, and TXT files.

Acceptance criteria:
- User selects one or more files.
- Supported formats upload without error.
- Unsupported formats show a clear error message.
- Uploaded files are copied into `data/documents`.

### FR2: Ingestion Pipeline

The system loads, chunks, embeds, and stores documents.

Acceptance criteria:
- Text extraction works for PDF, DOCX, and TXT.
- Chunks use the configured size and overlap from `.env`.
- Every chunk stores source filename and page metadata.
- Embeddings use the configured embedding model.
- Chunks persist in ChromaDB at `data/vectorstore`.

### FR3: Hybrid Retrieval

The system retrieves chunks with BM25 keyword search plus vector search, fused.

Acceptance criteria:
- A query returns the configured K chunks (default 4).
- Results include chunks found by exact keyword match.
- Results include chunks found by semantic similarity.
- Fusion combines both lists without duplicates.

### FR4: Reranking (Optional)

The system reranks retrieved chunks with Cohere Rerank when enabled.

Acceptance criteria:
- Reranking activates only when `CO_API_KEY` is set.
- The reranked list keeps the top `TOP_K_RERANK` chunks.
- The feature degrades gracefully to the fused list without a key.

### FR5: Answer Generation with Citations

The system answers from retrieved chunks and cites sources.

Acceptance criteria:
- The prompt includes the retrieved chunks and the question.
- The answer cites source document and page for each claim.
- When chunks lack the answer, the system says so instead of guessing.
- The answer and citations render together in the chat.

### FR6: Chat UI

The Streamlit app shows chat history, answers, and citations.

Acceptance criteria:
- User types a question and receives an answer.
- Chat history persists during the session.
- Each answer shows its sources.
- The full flow runs in the browser without errors.

### FR7: Evaluation Suite

The system evaluates answer quality with RAGAS.

Acceptance criteria:
- `scripts/evaluate.py` runs against an eval dataset.
- Metrics: faithfulness, answer relevancy, context precision.
- Results log to `data/eval/` with a timestamp.
- A sample eval score table appears in the README.

### FR8: Configuration

The system reads settings from `.env`.

Acceptance criteria:
- All keys in `.env.example` are documented.
- Missing `OPENAI_API_KEY` produces a clear startup message.
- Chunk size, overlap, and K changes take effect without code edits.

## 5. Non-Functional Requirements

| Category | Requirement |
|---|---|
| Performance | A chat answer returns in under 30 seconds on a normal connection |
| Usability | A new user runs the app in under 15 minutes following the guide |
| Reliability | No crash on empty corpus, missing key, or unsupported file |
| Security | API key stays out of the repo and out of the UI |
| Portability | Runs on Windows, macOS, and Linux with Python 3.11+ |
| Maintainability | Modules separated by concern: ingest, retrieve, generate, chain |
| Cost | Eval runs use 10 to 20 questions to control API spend |

## 6. Out of Scope

- Multi-user accounts and authentication.
- Cloud hosting of the app.
- OCR for scanned documents.
- Real-time document watching or auto-ingest.
- Fine-tuned models.
- Mobile app.
- Streaming token-by-token output.

## 7. Release Criteria

The M1 to M5 milestones each end with a working feature and a passed check from `TEST_PLAN.md`. M6 ends with the repo on GitHub and Pages live.
