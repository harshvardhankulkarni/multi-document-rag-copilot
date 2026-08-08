# DEVELOPMENT.md

Development guide for the Multi-Document RAG Copilot.

## 1. Project Layout

```
app/            # pipeline modules
|-- ingest.py   # load, chunk, embed, store
|-- retrieve.py # hybrid retrieval + rerank
|-- generate.py # grounded answer from chunks
`-- chain.py    # compose load/retrieve/generate
frontend/
`-- streamlit_app.py   # chat + upload UI
scripts/
`-- evaluate.py        # RAGAS eval runner
tests/
`-- test_retrieval.py
docs/           # this documentation set
data/           # documents, vectorstore, eval (not committed)
```

## 2. Development Environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Set your `OPENAI_API_KEY` in `.env`.

## 3. Coding Conventions

- Each pipeline stage lives in its own module: ingest, retrieve, generate, chain.
- Functions return pydantic models so data flow is typed.
- Read config from `.env` at the module level, not hard-coded.
- Keep API calls inside their owning module. `generate` calls the LLM, `ingest` embeds.
- Write a test when you add a retrieval feature.
- Do not commit secrets, the vector store, or uploaded files.

## Build Order

Follow the milestones. Do not skip ahead.

M1 ingestion: `app/ingest.py`. Verify a PDF becomes queryable chunks in ChromaDB.

M2 retrieval: `app/retrieve.py` plus `tests/test_retrieval.py`. Verify a query returns relevant chunks.

M3 generation: `app/generate.py` and `app/chain.py`. Verify an end-to-end question returns citations.

M4 UI: `frontend/streamlit_app.py`. Verify upload and chat in a browser.

M5 evaluation: `scripts/evaluate.py`. Verify it prints and logs metrics.

M6 release: finish this documentation, push to GitHub, enable Pages.

## 5. Common Workflow

Edit a module, run its test, then verify against a sample query.

```bash
python -m pytest tests/ -v
python -c "from app.retrieve import build_index, retrieve; print(retrieve('What is the refund policy?')[:2])"
```

Rebuild the index after you change the corpus:

```bash
python -c "from app.ingest import ingest_documents; ingest_documents(['data/documents/policy.pdf'])"
```

## 6. Commit and Push

```bash
git add .
git commit -m "feat: describe the change"
git push
```

Write clear commit messages in the conventional style: `feat`, `fix`, `docs`, `test`.

## 7. Quality Gates

- All automated tests pass.
- Manual checklist in `TESTING.md` passes.
- The eval score table in the README is current.
- `.env`, `data/vectorstore`, and `data/documents` are not in the commit.

## 8. Debugging Tips

Slow retrieval: confirm the ChromaDB index was rebuilt after a chunk size change.

Bad citations: check chunk metadata carries `source` and `page`.

Missing exact match: confirm BM25 index built over the latest chunks.

Empty answer: check the API key and quota in `.env`.