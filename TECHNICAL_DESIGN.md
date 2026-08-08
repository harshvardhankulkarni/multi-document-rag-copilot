# TECHNICAL_DESIGN.md

Technical design for the Multi-Document RAG Copilot.

## 1. System Overview

The system is a local RAG (Retrieval-Augmented Generation) pipeline. RAG means the system retrieves relevant document pieces before generating an answer, so the answer is grounded in the source content instead of guessed. Four stages run in order: ingestion, retrieval, reranking, generation. A Streamlit app drives ingestion and chat. An evaluation script scores the whole pipeline.

## 2. Architecture Diagram

```
User documents (PDF / DOCX / TXT)
        |  pypdf / unstructured
        v
[ Document Loader + Chunker ]   (split by structure, overlap)
        |  text-embedding-3-small
        v
[ Vector Store (ChromaDB) ]   (chunks + embeddings + metadata)
        |
User question --------------------> [Retrieval]
                                          | hybrid: BM25 + vector, fused
                                          | rerank (optional, Cohere)
                                          v
                              [ Retrieved top-k chunks ]
                                          |
                                          v
                          [ LLM Generation with citations ]
                                          |  gpt-4o-mini
                                          v
                          Answer + source citations
```

See `assets/architecture-diagram.html` for the visual version.

## 3. Component Table

| Component | Module | Responsibility |
|---|---|---|
| Document loader | app/ingest.py | Read PDF, DOCX, TXT into text |
| Chunker | app/ingest.py | Split text into 800-char chunks with 100 overlap |
| Embedder | app/ingest.py | Convert chunks to vectors with text-embedding-3-small |
| Vector store | app/ingest.py | Persist chunks and embeddings in ChromaDB |
| Keyword index | app/retrieve.py | BM25 index over chunk text for exact match |
| Hybrid fusion | app/retrieve.py | Combine BM25 and vector results (RAG Fusion) |
| Reranker | app/retrieve.py | Optional Cohere Rerank over fused results |
| Generator | app/generate.py | Prompt gpt-4o-mini with chunks, produce cited answer |
| Chain | app/chain.py | Compose retrieve and generate into one call |
| UI | frontend/streamlit_app.py | Upload, ingest trigger, chat with citations |
| Eval | scripts/evaluate.py | Run RAGAS metrics and log results |
| Tests | tests/test_retrieval.py | Verify retrieval returns relevant chunks |

## 4. Module Responsibilities

### app/ingest.py

Loads files, splits text, embeds chunks, stores to ChromaDB. Functions: `load_documents(paths)`, `chunk_text(text)`, `embed_and_store(chunks)`, `ingest_documents(paths)`.

Chunking uses a recursive splitter. Chunk size and overlap come from `.env`. Every chunk carries metadata: `source` (filename), `page` (page number), `chunk_id`.

### app/retrieve.py

Builds the hybrid retriever. A BM25 index runs over the chunk texts for keyword matching. A ChromaDB query runs for semantic matching. RAG Fusion merges the two ranked lists into one. When `CO_API_KEY` is set, Cohere Rerank reorders the fused list.

### app/generate.py

Builds the prompt with the question and the retrieved chunks. Instructs the model to answer only from the chunks and to cite `[source, page]` for every claim. Returns the answer text and the citation list.

### app/chain.py

Composes the pipeline. `ask(question)` retrieves chunks, reranks them, generates the answer, and returns a typed result with `answer`, `citations`, and `retrieved_chunks`.

### frontend/streamlit_app.py

Two areas: upload and chat. The upload area saves files to `data/documents` and triggers ingestion. The chat area sends questions to `ask()` and renders answers with citations.

### scripts/evaluate.py

Loads an eval dataset of questions with ground-truth answers and contexts. Runs RAGAS metrics: faithfulness, answer relevancy, context precision. Logs scores to `data/eval/` with a timestamp.

## 5. Design Decisions

| Decision | Choice | Reason |
|---|---|---|
| Retrieval strategy | Hybrid BM25 + vector, fused | Keyword search finds exact terms, vector search finds meaning. Together recall beats either alone |
| Chunk size | 800 characters | Small enough to keep context tight, large enough to carry a full idea |
| Chunk overlap | 100 characters | Keeps sentences that span the split boundary |
| Retrieval K | 4 | Enough context for a grounded answer, small enough for a tight prompt |
| Vector store | ChromaDB local | Runs without a server, simple for a demo |
| Reranker | Cohere, optional | Boosts precision but needs a second API key, so it stays optional |
| Embeddings | text-embedding-3-small | Good quality at low cost |
| LLM | gpt-4o-mini | Cheap and reliable at grounded answers |
| Eval | RAGAS | Standard library for RAG quality metrics |
| Typing | pydantic models | Clear data flow between modules |

## 6. Data Flow Details

Ingestion path: file bytes to text to chunks to vectors to ChromaDB. Each step keeps the metadata chain so a chunk always points back to its source file and page.

Query path: question text to fused ranked chunks to reranked chunks to prompt to answer. Citations come from the metadata of the chunks that survived retrieval.

## 7. File Organization

```
Multi-Document-RAG-Copilot/
|-- app/
|   |-- __init__.py
|   |-- ingest.py        # load, chunk, embed, store
|   |-- retrieve.py      # hybrid retrieval + rerank
|   |-- generate.py      # grounded answer from chunks
|   `-- chain.py         # compose load/retrieve/generate
|-- data/
|   |-- documents/       # raw uploaded docs (not committed)
|   |-- vectorstore/     # Chroma db (not committed)
|   `-- eval/            # eval results
|-- frontend/
|   `-- streamlit_app.py # chat + upload UI
|-- scripts/
|   `-- evaluate.py      # RAGAS eval runner
|-- tests/
|   `-- test_retrieval.py
|-- docs/
|   |-- README.md
|   |-- ARCHITECTURE.md
|   |-- GETTING-STARTED.md
|   |-- DEVELOPMENT.md
|   |-- TESTING.md
|   `-- CONFIGURATION.md
|-- pyproject.toml
|-- requirements.txt
|-- .gitignore
|-- README.md
`-- .env.example
```

## 8. Configuration Surface

All tuning lives in `.env`. See `docs/CONFIGURATION.md` for the full reference.

## 9. Trade-offs and Notes

- Hybrid retrieval costs more code than vector-only but demonstrates the concept interviewers ask about.
- Reranking adds a second vendor dependency. Keep it optional and failure-safe.
- The pipeline is synchronous. A chat request blocks until the LLM answers. Fine for a demo.
- Evaluation costs API tokens. Keep the eval set small and log everything.
