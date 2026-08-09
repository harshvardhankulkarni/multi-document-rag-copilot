# ARCHITECTURE.md

Architecture documentation for the Multi-Document RAG Copilot.

## 1. Overview

The system is a local RAG (Retrieval-Augmented Generation) pipeline. RAG retrieves relevant document pieces before generating an answer, so the answer is grounded in the source content. The pipeline has four stages: ingestion, chunking and embedding, hybrid retrieval, and grounded generation. A Streamlit app drives chat and upload. A RAGAS script scores answer quality.

Everything runs on your machine. The corpus is 16 public-domain Project Gutenberg books. No data leaves your computer except the LLM prompt and answer, sent only to the provider you configured.

## 2. Data Flow

```
Project Gutenberg books (16)
        |  scripts/download_corpus.py
        v
[ data/corpus/*.txt ]
        |  app/ingest.py: split into 800-char chunks (100 overlap)
        |  embed locally with all-MiniLM-L6-v2
        v
[ ChromaDB vector store ]  (data/vectorstore, 16,364 chunks)
        ^
        |               user question
        |                     |
        |       [ hybrid retrieval: BM25 + vector ]
        |       [ reciprocal rank fusion (RRF)   ]
        |                     |
        |       [ top-4 chunks with source metadata ]
        |                     |
        |       [ LLM generation with citations ]
        |                     |   provider chain:
        |                     |   OpenRouter -> Gemini -> OpenAI
        |                     v
        |      cited answer + sources
        |
Data flows through one bridge: [app/chain.py] composes retrieve + generate.

## 3. Components

| Component | Module | Responsibility |
|---|---|---|
| Corpus downloader | scripts/download_corpus.py | Fetch the 16 Gutenberg books into data/corpus |
| Ingest | app/ingest.py | Chunk text, embed locally, persist to ChromaDB |
| Embedder | app/ingest.py / app/retrieve.py | all-MiniLM-L6-v2, local download from Hugging Face once |
| Vector store | data/vectorstore | ChromaDB persistent store, gitignored |
| Keyword index | app/retrieve.py | BM25Okapi over all chunk texts |
| Hybrid fusion | app/retrieve.py | Reciprocal rank fusion of BM25 + vector ranks |
| Generator | app/generate.py | 3-provider failover chain, cited answers |
| Chain | app/chain.py | Compose retrieve and generate |
| UI | frontend/streamlit_app.py | Upload, re-ingest, chat, citation pills |
| Eval | scripts/evaluate_ragas.py | RAGAS faithfulness + relevancy over the eval set |

## 4. Design Decisions

| Decision | Choice | Reason |
|---|---|---|
| Retrieval | Hybrid BM25 + vector, fused with RRF | Keyword finds exact terms, vector finds meaning. RRF merges ranks with no score calibration |
| RRF constant | 60 | Standard value; weights early ranks more |
| Chunk size | 800 chars, 100 overlap | Tight context with sentence continuity |
| Retrieval K | 4 | Enough grounding, small prompt |
| Embedder | all-MiniLM-L6-v2, local | Free, offline after first load, no API cost |
| Vector store | ChromaDB persistent | Runs without a server |
| LLM | OpenRouter (free) -> Gemini (free) -> OpenAI (paid) | Free-tier-first failover; the app answers even when one provider hits a daily cap |
| Eval | RAGAS 0.4.3 | Standard LLM-judged quality metrics |

## 5. Module Responsibilities

### scripts/download_corpus.py

Downloads each book from Project Gutenberg into `data/corpus/gutenberg-<name>.txt`. Idempotent: skips files that already exist. The corpus is gitignored; a fresh clone runs this script first.

### app/ingest.py

Splits each text file into chunks of `CHUNK_SIZE` characters with `CHUNK_OVERLAP` overlap. Every chunk carries metadata: `source` filename and `chunk_id`. Writes to the ChromaDB collection named `corpus`. Deleting the vector store folder forces a full re-ingest.

### app/retrieve.py

Builds a BM25 index over all stored chunk texts for keyword match. Queries ChromaDB for semantic match with the same local embedder. Fuses the two ranked lists with reciprocal rank fusion and returns the top-k chunks with their text and source. No reranker: the RRF fusion is the final ranker.

### app/generate.py

Builds the prompt with the question and retrieved chunks. Tells the model to answer only from the chunks and cite `[source]` parenthesis. Tries providers in order until one answers. If all three fail, returns each provider's real error message so the UI shows exactly what broke.

Today's chain: OpenRouter `openai/gpt-oss-20b:free` -> Gemini `gemini-2.5-flash` -> OpenAI `gpt-4o-mini`.

### app/chain.py

Composes the pipeline. `answer_question(question)` retrieves, generates, and returns a dict with `question`, `answer`, and `citations` (source + excerpt each).

### frontend/chat.py

Streamlit app: a document sidebar lists the corpus, an upload widget and a re-ingest button in the upload tab run ingestion, and the chat area sends questions to `answer_question` and renders answers with citation pills.

### scripts/evaluate_ragas.py

Runs RAGAS metrics on a fixed eval set (15 questions with human ground truth in `scripts/eval_set.json`). Two metrics:
- Faithfulness: judge checks whether the answer's claims are supported by the retrieved chunks.
- Answer relevance (AnswerRelevancy): judge checks whether the answer actually addresses the question.
The judge uses the same OpenAI-compatible chain, defaulting to Gemini. Results write to `data/eval/`.

## 6. Configuration

Tuning lives in `.env` (`OPENROUTER_*`, `GEMINI_*`, `OPENAI_*`, chunk and retrieval knobs). Full reference: `CONFIGURATION.md`.

## 7. Data and Secrets

- `data/corpus/` holds the downloaded books. Not committed.
- `data/vectorstore/` holds the ChromaDB files. Not committed.
- `data/eval/` holds evaluation results. Not committed.
- `.env` holds provider keys. Not committed.
- `.env.example` is the committed template with empty values.

## 8. Trade-offs

- Hybrid retrieval costs more code than vector-only. The payoff is better recall on exact terms and a stronger interview story.
- The chain is synchronous: a chat request blocks until the LLM answers. Fine for a demo.
- The free model OpenRouter caps at 50 requests/day. The failover keeps the app alive; expect more fallbacks on heavy days.
- Embeddings are local and fast once the model is cached locally (about 90 MB).