# CONFIGURATION.md

Configuration reference for the Multi-Document RAG Copilot.

All settings live in a `.env` file at the project root. The committed template is `.env.example`. Rename it and fill in your secrets.

```bash
cp .env.example .env
```

## 1. Required Keys

| Key | Example | Purpose |
|---|---|---|
| OPENAI_API_KEY | sk-your-key | Authenticates OpenAI calls for embeddings and generation |
| LLM_MODEL | gpt-4o-mini | Model that writes answers |
| EMBEDDING_MODEL | text-embedding-3-small | Model that turns text into vectors |
| VECTOR_STORE | ./data/vectorstore | Path for the ChromaDB files |
| CHUNK_SIZE | 800 | Character size of each chunk |
| CHUNK_OVERLAP | 100 | Characters shared between adjacent chunks |
| RETRIEVAL_K | 4 | Number of chunks retrieved per question |
| TOP_K_RERANK | 4 | Number of chunks kept after reranking |

## 2. Optional Keys

| Key | Purpose |
|---|---|
| CO_API_KEY | Cohere key that enables Rerank. Reordering is skipped when this is missing |

## 3. Values and Tuning

OPENAI_API_KEY

Your secret key. Never commit it. Missing key produces a clear startup message. Keep the key out of the repo and the UI.

LLM_MODEL

The chat model. `gpt-4o-mini` gives good grounded answers at low cost.

EMBEDDING_MODEL

The embedding model. `text-embedding-3-small` balances quality and cost.

VECTOR_STORE

Directory for ChromaDB. Works with a relative path like `./data/vectorstore`.

CHUNK_SIZE

Characters per chunk. 800 is a good start. Too large loses context. Too small loses information. Change it, then re-ingest because the stored index reflects the old size.

CHUNK_OVERLAP

Characters shared between neighboring chunks. Keeps sentences that cross a split boundary intact. 100 works with an 800 size.

RETRIEVAL_K

How many chunks reach the LLM. 4 gives enough grounding for a tight prompt. Larger values add context and cost.

TOP_K_RERANK

How many chunks survive reranking. Keep it at or below `RETRIEVAL_K`.

CO_API_KEY

Enables Cohere Rerank. When missing, the pipeline returns the fused list unchanged. No crash.

## 4. Data Folder Config

| Folder | Purpose | Committed |
|---|---|---|
| data/documents | Uploaded source files | No |
| data/vectorstore | ChromaDB index | No |
| data/eval | Evaluation results | No |

Add all of `data/` to `.gitignore`.

## 5. Full Example

```
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
VECTOR_STORE=./data/vectorstore
CHUNK_SIZE=800
CHUNK_OVERLAP=100
RETRIEVAL_K=4
TOP_K_RERANK=4
CO_API_KEY=
```

## 6. Rules

- Never commit `.env`.
- End the `.env` file with a newline. python-dotenv skips a last line without one.
- After changing chunk settings, re-ingest the documents.
- `.env.example` matches the real keys and is safe to commit.