# AGENTS.md — Multi-Document RAG Copilot (P2)

A RAG (Retrieval-Augmented Generation) chat copilot. It answers questions from a large document set with citations and scores its own answer quality with RAGAS. Harsh's interview magnet for GenAI roles. Build this after P5.

Read `AI_MEMORY.md` first. Follow `ROADMAP.md` in order. Harsh is a beginner. Explain each concept in plain words with a concrete example before writing code.

## Build status (2026-08-09)
- Planning + docs: complete. 16 docs in root, 6 GSD docs in `docs/`.
- Data: READY. 16 Project Gutenberg books in `data/corpus/`. Gitignored, not committed.
- Implementation: COMPLETE. Levels 1-5 built. Level 5 eval script + 15-question eval set done; scoring run blocked today by exhausted free quotas (OpenRouter 50/day, Gemini 20/day per model, OpenAI 0 credits). Script skips quota-blocked questions cleanly.
- Index: 16,364 chunks in Chroma at `data/vectorstore` (16 books).
- Fix: corpus script had wrong Gutenberg ID for Tess (1080 was Swift). Now 110, verified by chunk count + query.
- LLM: 3-provider failover chain in `app/generate.py` (OpenRouter free -> Gemini free -> OpenAI). ALL THREE KEYS IN .env. OpenRouter key valid (429 = 50/day free cap, resets daily). Gemini verified answering (free tier caps ~20-250 req/day per model; today's quota exhausted). OpenAI key valid but 0 credits (429 insufficient_quota). Fail-all path returns each provider's error.
- UI: `frontend/streamlit_app.py` (Linear theme) + 3 theme prototypes in `frontend/theme-*.html`. Server runs with `--server.fileWatcherType none` (watcher crashes on torchvision).
- Release: requirements.txt merged + pinned (ragas==0.4.3, langchain-community==0.4.1), 6 GSD docs rewritten to the real build, README synced, .gitignore covers data/eval + data/processed. PUSHED to GitHub (68f3e8d), Pages live: https://harshvardhankulkarni.github.io/multi-document-rag-copilot/ (HTTP 200).
- Cloud deploy (2026-08-10): Streamlit Cloud prep pushed (9d0553c). 16 Gutenberg books now committed (~10MB, .gitignore whitelists gutenberg-*.txt only; personal uploads stay ignored). app auto-builds the vector index on first boot (_ensure_index in frontend/streamlit_app.py). .streamlit/config.toml added (fileWatcherType none). DEPLOYMENT.md written (mirrors P5). AppTest: 0 exceptions. Final step is manual: share.streamlit.io → new app → repo harshvardhankulkarni/multi-document-rag-copilot → main → frontend/streamlit_app.py → Settings Secrets: OPENROUTER_API_KEY, GEMINI_API_KEY, OPENAI_API_KEY.

## Progress sheet (update after each session)
| Milestone | Status | Notes |
|---|---|---|
| M1 Setup + corpus | Done | venv (3.11), requirements.txt, 16 books verified (Tess ID 110) |
| M2 Chunking + embeddings | Done | 16,364 chunks in Chroma, query verified |
| M3 Retrieval (hybrid) | Done | BM25 + vector fused, RRF, citations working. Reranker skipped |
| M4 Generate + citations | Done | 3-provider failover, real per-provider errors on all-fail |
| M5 UI | Done | Linear theme, chat + upload + citations, AppTest verified |
| M6 RAGAS eval | Done | scripts/evaluate_ragas.py + eval_set.json (15 Qs). Free quotas exhausted on run day; script skips blocked Qs; rerun for scores |
| M7 Docs + GitHub | Done | Pushed 68f3e8d, Pages live HTTP 200. Eval scores need a quota-reset rerun |
| M8 Streamlit Cloud | In progress | Prep pushed 9d0553c (corpus committed, auto-index bootstrap, DEPLOYMENT.md). Final step manual on share.streamlit.io |

## Commands
Only one script runs today; the rest land with their milestone.

- Rebuild corpus (run from repo root): `python scripts/download_corpus.py`. Writes `data/corpus/gutenberg-<name>.txt`.
- venv activation on this git-bash host: `source venv/bin/activate`.
- Planned (documented in `README.md`, not yet implemented): `pip install -r requirements.txt` and `streamlit run frontend/streamlit_app.py`.
- Dependency list lives in `AI_MEMORY.md` section 3. Create `requirements.txt` at M1.

## Milestone order
`ROADMAP.md` numbers steps as Levels 1-5; `AGENTS.md`/`AI_MEMORY.md` track M1-M6. Same order: corpus setup, chunk + embed, hybrid retrieval, generate with citations, UI, eval + release. End every step with a real terminal run and show the output. Do not proceed without proof.

## Conventions
- Teaching: explain one concept at a time (embeddings, chunking, vector store, hybrid search, reranking) with a concrete example. Ask before skipping any step.
- Data: public domain only. No real workplace docs, no client names.
- Secrets: `.env` only, never commit. `.env.example` has empty values and a trailing newline (python-dotenv skips the last line without it).
- UI (M5): present 2-3 theme options as pages, Harsh picks one, build only that one. No UI work before M5.
- Vector store: Chroma persists to `data/vectorstore` (gitignored). Re-ingest after any chunk-size change; the old index is stale.
- After every session update 4 places: `AGENTS.md` status + progress sheet, `ROADMAP.md` tracker, `AI_MEMORY.md` progress note, `PROGRESS.md` master table in AI Projects root.
- Commit style (from git log): short lowercase prefixes like `init:` and `add:`.

## Pitfalls
- Toolchain mismatch on this machine: `python3` is 3.14.4, `python` is 3.11.15, `pip` maps to 3.11. AI deps (chromadb, ragas) prefer 3.11. `uv` is installed as an alternative.
- `data/corpus/` is gitignored on purpose (bulky). A fresh clone needs the download script to run first.
- `data/processed/` is empty and unused so far. `assets/architecture-diagram.html` is the visual pipeline doc.
- Never commit `.env`, `data/vectorstore/`, or any real company data. P3 data is fictional (HMK Solutions); P3 rules never spill into this repo.
- Skills to load before building: `rag-pipelines`, `huggingface-hub`, `architecture-diagram`, `claude-design`, `popular-web-designs` (see `SKILLS.md`).