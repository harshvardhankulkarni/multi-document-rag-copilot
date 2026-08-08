# ARCHITECTURE.md

Architecture documentation for the Multi-Document RAG Copilot.

## 1. Overview

The system is a local RAG (Retrieval-Augmented Generation) pipeline. RAG retrieves relevant document pieces before generating an answer, so the answer is grounded in the source content. The app runs through four stages: ingestion, retrieval, reranking, and generation. A Streamlit app drives ingestion and chat. An evaluation script scores quality.

## 2. Data Flow

```
User documents (PDF / DOCX / TXT)
        |  pypdf / unstructured
        v
[ Document Loader + Chunker ]
        |  text-embedding-3-small
        v
[ Vector Store (ChromaDB) ]      (chunks + embeddings + metadata)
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

A visual version lives at `assets/architecture-diagram.html` in the top level.

## 3. Components

| Component | Module | Responsibility |
|---|---|---|
| Document loader | app/ingest.py | Read PDF, DOCX, TXT into text |
| Chunker | app/ingest.py | Split text into chunks with overlap |
| Embedder | app/ingest.py | Convert chunks to vectors |
| Vector store | app/ingest.py | Persist chunks and embeddings in ChromaDB |
| Keyword index | app/retrieve.py | BM25 index over chunk text |
| Hybrid fusion | app/retrieve.py | Combine BM25 and vector results |
| Reranker | app/retrieve.py | Optional Cohere Rerank |
| Generator | app/generate.py | Produce cited answer from chunks |
| Chain | app/chain.py | Compose retrieve and generate |
| UI | frontend/streamlit_app.py | Upload + chat + citations |
| Eval | scripts/evaluate.py | RAGAS metrics, log results |
| Tests | tests/test_retrieval.py | Verify retrieval relevance |

## 4. Design Decisions

| Decision | Choice | Reason |
|---|---|---|
| Retrieval | Hybrid BM25 + vector, fused | Keyword finds exact terms, vector finds meaning. Together recall is higher |
| Chunk size | 800 chars, 100 overlap | Tight context with sentence continuity |
| Retrieval K | 4 | Enough grounding, small prompt |
| Vector store | ChromaDB local | Runs without a server |
| Reranker | Cohere, optional | Precision boost, needs a second key |
| Embeds | text-embedding-3-small | Good quality at low cost |
| LLM | gpt-4o-mini | Cheap, solid at grounded answers |
| Eval | RAGAS | Standard quality metrics |

## 5. Module Responsibilities

### app/ingest.py

Loads files, splits text, embeds chunks, stores to ChromaDB. Every chunk carries metadata: `source` filename, `page`, `chunk_id`.

### app/retrieve.py

Builds a BM25 index over chunk text for keyword match. Queries ChromaDB for semantic match. Fuses the two ranked lists. Reranks with Cohere when a key exists.

### app/generate.py

Builds the prompt with the question and retrieved chunks. Tells the model to answer only from the chunks and cite `[source, page]`. Returns the answer and citation list.

### app/chain.py

Composes the pipeline. `ask(question)` retrieves, reranks, generates, and returns a typed Answer with citations.

### frontend/streamlit_app.py

Upload area saves files and triggers ingestion. Chat area sends questions to `ask()` and renders answers with citations.

### scripts/evaluate.py

Runs RAGAS metrics on an eval dataset. Writes timestamped scores to `data/eval/`.

## 6. Configuration

All tuning lives in `.env`. Load it from the app entry points. Full reference: `CONFIGURATION.md`.

## 7. Data and Secrets

- `data/vectorstore` holds the ChromaDB files. Not committed.
- `data/documents` holds uploaded source files. Not committed.
- `.env` holds the OpenAI key. Not committed.
- `.env.example` is the committed template with empty values.

## 8. Trade-offs

- Hybrid retrieval costs more code than vector-only. The payoff is better recall and a strong interview answer.
- Reranking adds a second vendor key. It stays optional and fails safe.
- The pipeline is synchronous. A chat request blocks until the LLM answers. Acceptable for a demo.
- Evaluation costs API tokens. Keep the eval set small and log every run.