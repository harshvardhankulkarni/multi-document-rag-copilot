# AI_MEMORY.md

Read this file first. It gives you the full context of project P2, Multi-Document RAG Copilot, so you start building with zero prior knowledge. The source of truth is `Plan_Multi-Document-RAG-Copilot.md` in this folder.

## 0. Progress Note (2026-08-09)

- Level 1 basics taught and passed: RAG, embeddings, vector store, chunking, grounding. Checkpoint explanations verified in chat.
- Level 2 done: venv (Python 3.11.15), requirements.txt, `app/ingest.py`, 16,364 chunks in Chroma `data/vectorstore`.
- Corpus bug fixed: script had Gutenberg ID 1080 (Swift, A Modest Proposal) for Tess. Now 110. Re-downloaded + re-ingested. Verified by query "Angel Clare / Tess" returning real Tess text.
- Environment pitfall: Hermes app leaks PYTHONPATH into terminals. Every Python/pip command needs `env -u PYTHONPATH` or packages resolve from the app venv.
- LLM choices (user pick): 3-provider failover chain in `app/generate.py`: OpenRouter free (`openai/gpt-oss-20b:free`) -> Gemini free (`gemini-2.5-flash`, Google AI Studio key `AQ...`) -> OpenAI (gpt-4o-mini). Tried in order; first success wins; every error (429 cap, 401 key, 5xx) skips to next. Embeddings local `all-MiniLM-L6-v2` (OpenRouter has no free embedding models).
- Level 3 done: `app/retrieve.py` hybrid (BM25 + vector, RRF fuse), `app/generate.py` grounded citations, `app/chain.py` end-to-end. OpenRouter free tier hit its 50/day cap; generation returns a clean message and the citations still display.
- Level 4 done: Harsh picked the Linear dark theme from 3 prototypes (`frontend/theme-*.html`). Built `frontend/streamlit_app.py`: document sidebar + upload/reingest trigger + chat + citation pills. Verified with Streamlit AppTest (0 exceptions, question answered through real pipeline).
- Key status 2026-08-09 (final): all 3 keys in .env. OpenRouter `sk-or-v1...` restored and verified valid — 429 is the 50 free requests/day cap (remaining 0 today, resets daily). Gemini key (AQ...) verified answering. OpenAI key sk-admin-... valid but 0 credits (429 insufficient_quota); add billing at platform.openai.com to enable. Chain tries openrouter -> gemini -> openai; fail-all path returns per-provider error detail. Lesson: never write `.env` without reading it first.
- Next: Level 5 evaluation (RAGAS) and Level 6 finalize (GSD docs, GitHub Pages).
- Level 5 (2026-08-09 evening): RAGAS eval built. `scripts/evaluate_ragas.py` (Faithfulness + AnswerRelevancy, judge = Gemini via ChatOpenAI/OpenAI-compatible endpoint), `scripts/eval_set.json` (15 questions, ground truth, expected source). Dependency matrix pinned in requirements.txt: ragas==0.4.3 + langchain-community==0.4.1 (0.4.2 splits vertexai and breaks ragas import), streamlit + plotly merged from requirements-ui.txt (file deleted).
- Eval run reality: free quotas exhausted on eval day. OpenRouter 50/day used, Gemini free tier caps ~20 requests/day per model (gemini-2.5-flash, then gemini-flash-latest alias, all exhausted), OpenAI 0 credits. Script skips quota-blocked questions with `[eval] SKIP (provider quota)` and writes a `blocked_by_quota` summary. Rerun `python scripts/evaluate_ragas.py` after reset or with credits for real scores.
- Release prep done: 6 GSD docs (docs/*.md) rewritten from the planning-era OpenAI-only/Cohere/rerank content to the real build (3-provider chain, local embeddings, RRF, no reranker). README.md synced. .gitignore now covers data/eval/ and data/processed/. Git push + Pages pending (M7).

## 1. Project Identity

- Project name: Multi-Document RAG Copilot
- Short name: P2
- Owner: Harsh Kulkarni
- GitHub user: harshvardhankulkarni
- Repo name: Multi-Document-RAG-Copilot
- Repo URL: https://github.com/harshvardhankulkarni/Multi-Document-RAG-Copilot
- Pages URL: https://harshvardhankulkarni.github.io/Multi-Document-RAG-Copilot/
- Role target: GenAI Developer / RAG Engineer / Data + AI
- One line: A chat assistant that answers questions from company documents with citations, evaluated for answer quality.

WHICH DATA TO USE: document corpus in `data/corpus/` (16 public-domain books, via `scripts/download_corpus.py`). See `DATA_SOURCE.md`.

## 2. Why, Who, When

Why: RAG (Retrieval-Augmented Generation) is the standard question in GenAI and AI engineer interviews. Most candidates stop at "it answers questions". This project proves answer quality with evaluation metrics. It shows the full RAG lifecycle and verified work.

Who: knowledge workers who need answers from large document sets, such as support, legal, research, and operations teams. The demo user uploads documents and asks questions instead of reading files. Harsh uses it to show a scored RAG system to a recruiter.

When: when documents are too large or scattered to read fully and fast cited answers are needed. When the answer must be grounded in the source document. On the resume and in interviews for roles that ask about RAG, embeddings, or evaluated GenAI systems.

## 3. Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Language | Python 3.11+ | Standard for AI dev |
| LLM | OpenAI GPT-4o-mini | Cheap, solid at grounded answers |
| Framework | LangChain | Retrievers, document loaders, chains |
| Embeddings | OpenAI text-embedding-3-small | Quality, low cost |
| Vector store | ChromaDB (local) | Easy to run and demo |
| Hybrid search | BM25 keyword + vector (RAG Fusion) | Better retrieval than vector alone |
| Reranker | Cohere Rerank (optional) | Boost precision |
| UI | Streamlit | Chat interface + doc upload |
| Evaluation | RAGAS + custom scripts | Faithfulness, relevancy, retrieval metrics |
| Docs parser | pypdf, unstructured | Extract text from PDFs and DOCX |

requirements.txt contents:

```
langchain
langchain-openai
unstructured
pypdf
chromadb
rank_bm25
openai
streamlit
pandas
ragas
numpy
```

## 4. .env Configuration

Create a `.env` file at the project root. Never commit `.env`.

```
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
VECTOR_STORE=./data/vectorstore
CHUNK_SIZE=800
CHUNK_OVERLAP=100
RETRIEVAL_K=4
TOP_K_RERANK=4
```

Optional key, only when reranking is enabled:

```
CO_API_KEY=your_cohere_key
```

Commit `.env.example` with the same keys and empty values. Add `.env` to `.gitignore`.

## 5. Architecture Summary

Data flow:

```
User documents (PDF / DOCX / TXT)
        |  pypdf / unstructured
        v
[ Document Loader + Chunker ]   (split by structure, overlap)
        |  embedding model
        v
[ Vector Store (ChromaDB) ]   (chunks + embeddings + metadata)
        |
User question --------------------> [Retrieval]
                                          | hybrid: BM25 + vector, fused
                                          | rerank (optional)
                                          v
                              [ Retrieved top-k chunks ]
                                          |
                                          v
                          [ LLM Generation with citations ]
                                          |
                                          v
                          Answer + source citations
```

Design decisions:

- Hybrid retrieval over pure vector search for better recall.
- Small chunks with overlap (800 chars, 100 overlap) for tight grounded context.
- Source and page metadata on every chunk so the answer cites.
- K = 4 retrieved chunks.

## 6. Folder Structure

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

## 7. Build Milestones

M1: Skeleton + document ingestion. Set up venv, requirements, folders. Build `ingest.py`: load PDF, chunk with overlap, embed, store to Chroma. Run on one PDF and confirm chunks stored.

M2: Retrieval. Build `retrieve.py`: hybrid vector + BM25, optional rerank. Write a search test. Confirm it returns relevant chunks for a sample query.

M3: Generation. Build `generate.py`: prompt LLM with retrieved chunks to answer with citations. Wire `chain.py` end to end. Test on a sample question.

M4: Streamlit UI. Build `frontend/streamlit_app.py`: file upload, ingestor trigger, chat box with answer and citations. Confirm full flow works in browser.

M5: Evaluation. Add `scripts/evaluate.py` with RAGAS. Create eval dataset, run faithfulness, answer relevancy, retrieval precision. Log results.

M6: Docs + GitHub + Pages. Write the 6 GSD docs in `docs/`. README includes a demo note and a sample eval score table. Push to GitHub, enable Pages.

## 8. Skills to Use

Load these Hermes skills while building. See `SKILLS.md` for details.

- rag-pipelines: RAG systems with embeddings, vector stores, retrieval.
- huggingface-hub: model and dataset discovery.
- architecture-diagram: visuals for the diagram.
- claude-design: HTML artifact design for UI options.
- popular-web-designs: real design systems for UI theme options.

## 9. Learning Goals

Core RAG concepts: text chunking, embeddings, vector stores, hybrid retrieval, reranking, grounded generation.

Evaluation: RAGAS metrics (faithfulness, answer relevancy, context precision and recall), why evals matter, how to log and report results.

Engineering: Streamlit chat app structure, pydantic-typed data flow, secrets handling, clean .env config, team-accepted project structure.

## 10. Pitfalls

- OpenAI key never in repo. `.env` ignored, commit `.env.example` only.
- Never commit `data/vectorstore` or `data/documents`. Add both to `.gitignore`.
- Chunk size balance: too large = context loss, too small = missing info. Start at 800 chars, tune later.
- Hybrid > vector-only. Always show BM25 + vector in the demo and explain it.
- Demo framing: this is demo-scope RAG on a sample corpus. Say that clearly.
- API cost: eval with GPT is cheap but not free. Use a small eval set of 10 to 20 questions.
- The `.env` file needs a trailing newline or python-dotenv skips the last line.
- ChromaDB persists to `data/vectorstore`. Re-ingest after changing chunk size, the old index is stale.

## 11. UI Rule

Each project ships its own unique UI with its own design rules. No shared favicon, no shared index.html, no shared dark theme. Do not copy any other repo's UI. Build the UI during the UI milestone only, not before.

On UI work: the user tells you the theme. Use UI and design expert agents to research current 3D animation and web design trends matching the theme. Present 2 to 3 distinct UI options as HTML pages. The user picks one, build only that one. Default to simple and readable, not decorative.

Default UI direction unless the user overrides: a document-reader + chat surface. Clean editorial layout, a human-friendly doc list, and a focused chat pane. Show the pipeline visually only when it serves the reader.

## 12. Doc Index

| File | Purpose |
|---|---|
| AI_MEMORY.md | This file. Start here. |
| BRD.md | Business requirements and success metrics |
| PRD.md | Product requirements and user stories |
| TECHNICAL_DESIGN.md | System design and data flow |
| API_SPEC.md | Internal function interfaces |
| TEST_PLAN.md | Manual validation and test cases |
| USER_GUIDE.md | How to use the app |
| DEPLOYMENT.md | How to run and ship |
| LEARNING_JOURNEY.md | What you learn per milestone |
| SKILLS.md | Hermes skills to load |
| assets/architecture-diagram.html | Visual diagram of the pipeline |
| DATA_SOURCE.md | Real data sources and synthetic fallback |
| docs/README.md | GSD repo landing page |
| docs/ARCHITECTURE.md | GSD architecture doc |
| docs/GETTING-STARTED.md | GSD setup doc |
| docs/DEVELOPMENT.md | GSD dev workflow doc |
| docs/TESTING.md | GSD testing doc |
| docs/CONFIGURATION.md | GSD config reference |
| Plan_Multi-Document-RAG-Copilot.md | The source plan, supersedes this file if they conflict |

## 13. Starting Point for a Fresh AI

1. Read `Plan_Multi-Document-RAG-Copilot.md` for the source plan.
2. Read this file for context.
3. Load the skills listed in `SKILLS.md`.
4. Set up the venv, requirements, folders, and `.env`.
5. Build M1, then M2 through M6 in order.
6. Run the manual validation checklist in `TEST_PLAN.md` before each milestone close.
7. Push to GitHub at M6 and enable Pages.
