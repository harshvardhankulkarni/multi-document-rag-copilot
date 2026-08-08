# Project Plan 2 — Multi-Document RAG Knowledge Copilot

**Owner:** Harsh Kulkarni
**Role target:** GenAI Developer / RAG Engineer / Data + AI
**Repo name:** `multi-document-rag-copilot`
**One line:** A chat assistant that answers questions from company documents with citations, evaluated for answer quality.

---

## 1. Project Overview

This is a demo project that showcases a complete RAG (Retrieval-Augmented Generation) system. It ingests multiple documents (PDFs, text, CSV), chunks and embeds them, stores them in a vector database, retrieves relevant chunks for each user question, and generates a cited answer from an LLM.

A Streamlit front end lets a user upload documents and chat. An evaluation script scores the RAG pipeline on faithfulness, answer relevancy, and retrieval precision so you can prove the quality of your implementation, not just that it runs.

Position it as: building production-grade RAG with measurable quality. This is a standard GenAI role interview topic, and showing you measure quality puts you above most candidates.

## Why we build this
RAG is the standard question in every GenAI and AI engineer interview, and most candidates stop at "it answers questions". You build this one with real evaluation metrics so you can prove answer quality, not just that it runs. It shows you understand the full RAG lifecycle and that you verify your work, which separates you from the majority.

### Who we build
- Anyone who needs answers from a large document set: support, legal, research, operations
- The demo user is a knowledge worker who uploads docs and asks questions instead of reading files
- You (Harsh) use it to show a scored, production-shaped RAG system to a recruiter

### When we use this
- When a user has documents too large or scattered to read fully and needs fast, cited answers
- When the answer must be grounded in the source document, not guessed
- On the resume and interview when the role asks for RAG, embeddings, or evaluated GenAI systems

### Goals
1. Demonstrate the full RAG pipeline: ingestion, embedding, retrieval, generation
- Show hybrid retrieval (semantic + keyword) with reranking
- Include an evaluation suite so you can report RAG quality metrics
- Ship professional GSD-standard GitHub repo and Pages site

### Non-Goals
- No distributed or cloud-scale vector DB (use local ChromaDB)
- No streaming UI complexity; a simple chat is enough for the demo

---

## 2. Tech Stack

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
| Docs parser | pypdf, unstructured | Extract text from PDFs/DOCX |

### Key Libraries (requirements.txt)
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

---

## 3. Architecture / Data Flow

```
User documents (PDF / DOCX / TXT)
        │  pypdf / unstructured
        ▼
[ Document Loader + Chunker ]   (split by structure, overlap)
        │  embedding model
        ▼
[ Vector Store (ChromaDB) ]   (chunks + embeddings + metadata)
        │
User question ────────────► [Retrieval]
                                  │ hybrid: BM25 + vector, fused
                                  │ rerank (optional)
                                  ▼
        [ Retrieved top-k chunks ]
                                  │
                                  ▼
        [ LLM Generation with citations ]
                                  │
                                  ▼
        Answer + source citations
```

Design decisions:
- Use hybrid retrieval over pure vector search for better recall.
- Keep each chunk small with overlap so context is tight and grounded.
- Always add source + page metadata so the answer can cite.

---

## 4. Configurations

Create a `.env` file at the project root. **Never commit `.env`.**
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

### Optional (for rerank backend)
```
CO_API_KEY=your_cohere_key   # if you enable Rerank
```

### Local setup
```
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
mkdir -p data/documents data/vectorstore data/eval
```

---

## 5. Prerequisites

- Python 3.11+ installed
- OpenAI API key (works with a small budget)
- Sample business documents to test (you can use public policy PDFs)
- Basic git + GitHub (harshvardhankulkarni)

---

## 6. Project Structure

```
Multi-Document-RAG-Copilot/
├── app/
│   ├── __init__.py
│   ├── ingest.py        # load, chunk, embed, store
│   ├── retrieve.py      # hybrid retrieval + rerank
│   ├── generate.py      # grounded answer from chunks
│   └── chain.py         # compose load/retrieve/generate
├── data/
│   ├── documents/       # raw uploaded docs (not committed)
│   ├── vectorstore/     # Chroma db (not committed)
│   └── eval/            # eval results
├── frontend/
│   └── streamlit_app.py # chat + upload UI
├── scripts/
│   └── evaluate.py      # RAGAS eval runner
├── tests/
│   └── test_retrieval.py
├── docs/
│   ├── ARCHITECTURE.md
│   ├── GETTING-STARTED.md
│   ├── DEVELOPMENT.md
│   ├── TESTING.md
│   └── CONFIGURATION.md
├── pyproject.toml
├── requirements.txt
├── .gitignore
├── README.md
└── .env.example
```

## 12. UI & Theme (per project, decided at build time)

Each project ships its own unique UI with its own design rules. No shared favicon, no shared index.html, no shared dark theme. Do not copy `customer-segmentation` or any existing repo's UI.

Rules:
- No favicon.svg or index.html is required in this repo. Build the UI during the UI milestone only.
- On UI work, the user tells you the theme to use.
- Use UI/design expert agents to research the latest 3D animation and web design trends matching the theme.
- Present 2-3 distinct UI options as HTML pages. The user picks one; build only that.
- Default to simple and readable, not decorative.

Default UI direction (unless overridden by the user): a document-reader + chat surface (Decide/Learn). Clean editorial layout, a human-friendly doc list, and a focused chat pane. Show the pipeline visually only when it serves the reader.

---

## 7. Build Milestones

**M1: Skeleton + document ingestion**
Set up venv, requirements, folders. Build `ingest.py`: load PDF, chunk with overlap, embed, store to Chroma. Run on one PDF and confirm chunks stored.

**M2: Retrieval**
Build `retrieve.py`: hybrid vector + BM25, optional rerank. Write a search test. Confirm it returns relevant chunks for a sample query.

**M3: Generation**
Build `generate.py`: prompt LLM with retrieved chunks to answer with citations. Wire `pipeline.py` end to end. Test on a sample question.

**M4: Streamlit UI**
Build `frontend/streamlit_app.py`: file upload, ingestor trigger, chat box with answer and citations. Confirm full flow works in browser.

**M5: Evaluation**
Add `scripts/evaluate.py` with RAGAS. Create eval dataset, run faithfulness / answer relevancy / retrieval precision. Log results.

**M6: Docs + GitHub + Pages**
Write the 6 GSD docs. README includes demo note + a sample eval score table. Push to GitHub, enable Pages.

---

## 8. What You'll Learn

**Core RAG concepts.**
- Text chunking: size and overlap matter for retrieval quality
- Embeddings and vector stores (ChromaDB)
- Hybrid retrieval (BM25 + vector) and why it beats pure vector search
- Reranking to improve top results
- Grounded generation to reduce hallucination

**Evaluation (your edge).**
- RAGAS metrics: faithfulness, answer relevancy, context precision/recall
- Why evals matter for production AI roles
- How to log and report eval results

**Engineering.**
- Streamlit chat app structure
- `pydantic`-typed data flow
- Secrets handling, clean `.env` config
- Project structure that a team would accept

---

## 9. GitHub Push

Repo name: **Multi-Document-RAG-Copilot** (github.com/harshvardhankulkarni)

After local work passes:
```
git init
git add .
git commit -m "feat: Multi-Document RAG Copilot"
git branch -M main
git remote add origin https://github.com/harshvardhankulkarni/Multi-Document-RAG-Copilot.git
git push -u origin main
```

Pages: default user repo Pages (`https://harshvardhankulkarni.github.io/Multi-Document-RAG-Copilot/`). Enable Pages on `main` root.

---

## 10. Validation / Testing

Include the 6 GSD docs. Manual validation checklist:
- [ ] ingest.py builds a Chroma DB from a test PDF
- [ ] retrieve.py returns relevant chunks for a query
- [ ] pipeline answers with citations
- [ ] Streamlit upload + chat works
- [ ] eval script outputs measurable metrics

---

## 11. Pitfalls / Notes for the Next AI

- **Secrets:** OpenAI key never in repo. `.env` ignored; commit `.env.example` only.
- **Never commit** `data/vectorstore` or `data/documents` (large binaries/built data). Add to `.gitignore`.
- **Chunk size balance:** too large = context loss; too small = missing info. Start 800 chars, tune.
- **Hybrid > vector-only:** always show BM25 + vector in the demo and explain it.
- **Demo framing:** this is demo-scope RAG on a sample corpus. Say that clearly.
- **API cost:** eval with GPT is cheap but not free; use a small eval set (10-20 questions).