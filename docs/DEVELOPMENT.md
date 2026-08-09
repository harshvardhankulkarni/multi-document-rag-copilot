# DEVELOPMENT.md

Development guide for the Multi-Document RAG Copilot.

## 1. Project Layout

```
app/            # pipeline modules
|-- ingest.py   # chunking + local embedding + Chroma store
|-- retrieve.py # hybrid retrieval: BM25 + vector + RRF
|-- generate.py # 3-provider failover LLM, cited answers
`-- chain.py    # compose retrieve + generate
frontend/
`-- streamlit_app.py      # chat + upload + re-ingest UI
scripts/
|-- download_corpus.py    # fetch the 16 Gutenberg books
|-- eval_set.json         # 15 eval questions + human ground truth
`-- evaluate_ragas.py     # RAGAS eval runner
docs/           # this documentation set
data/           # corpus, vectorstore, eval (all gitignored)
assets/         # visual architecture diagram (HTML)
```

## 2. Development Environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill the provider keys: OpenRouter at minimum; Gemini and OpenAI are optional failovers. See `CONFIGURATION.md`.

Toolchain note for this machine: `python` is 3.11, `pip` maps to it; some shells need `env -u PYTHONPATH venv/Scripts/python` to run imports cleanly.

## 3. Data Setup

```bash
python scripts/download_corpus.py
```

Downloads the 16 public-domain books into `data/corpus/`. Then ingest once:

```bash
python -c "from app.chain import answer_question; print(answer_question('Who is Tess Durbeyfield?')['answer'])"  # triggers lazy load + ingest if empty
```

The index lives in `data/vectorstore`. Delete that folder and re-run the ingest path to rebuild it.

## 4. Coding Conventions

- Each pipeline stage lives in its own module: ingest, retrieve, generate, chain.
- Read config from `.env` with `os.getenv` plus defaults at module level, never hard-coded.
- Keep API calls inside their owning module: `generate` calls the LLMs, `ingest` embeds, `evaluate_ragas` calls RAGAS.
- Retain the failover contract in `generate.py`: one provider error must never kill the answer path.
- Do not commit secrets, the vector store, or the downloaded corpus.

## 5. Milestone Build Order

Follow the order. Do not skip ahead. The roadmap is in `ROADMAP.md`.

- M1 setup + corpus: venv, requirements.txt, download script. Verify: 16 books in `data/corpus/`.
- M2 chunking + embeddings: `app/ingest.py`, Chroma 16,364 chunks. Verify: a query returns relevant chunks.
- M3 hybrid retrieval: `app/retrieve.py` BM25 + vector + RRF. Verify: exact-term and paraphrase queries both hit.
- M4 generate + citations: `app/chain.py` + `app/generate.py`. Verify: Ahab question returns a cited answer. Failover verified by forcing each provider.
- M5 UI: `frontend/streamlit_app.py`. Verify: upload tab, chat tab, citation pills render.
- M6 eval: `scripts/evaluate_ragas.py` + eval set. Verify: metrics print and log to `data/eval/`.
- M7 release: rewrite this doc set, push to GitHub, enable Pages.

## 6. Common Commands

```bash
# Run the app
streamlit run frontend/streamlit_app.py     # or: python -m streamlit ...

# Full pipeline, three smoke questions
python -c "from app.chain import main; main()"
```

## 7. Commit and Push

```bash
git add .
git commit -m "add: describe the change"
git push
```

Commit style is short lowercase prefixes: `init:`, `add:`, `fix:`, `docs:`.

## 8. Quality Gates

- The pipeline answers every eval-set question with citations.
- RAGAS faithfulness and answer relevance run and log to `data/eval/`.
- `.env`, `data/vectorstore/`, `data/corpus/`, `data/eval/`, `data/processed/` are not in the commit.

## 9. Debugging Tips

Slow first run: the model download (all-MiniLM-L6-v2, ~90–180 MB) happens once, then caches. Subsequent embeddings are local and fast.

Bad citations: check chunk metadata carries `source`; the four top fused chunks determine the context.

A provider shows an error in the UI: read the message. `429 Rate limit` means daily cap (OpenRouter). `insufficient_quota` means no billing (OpenAI). `401` means a wrong key. The chain falls to the next provider automatically.

The Streamlit watcher may crash scanning heavy packages (`ModuleNotFoundError: No module named torchvision`). Restart the server with `--server.fileWatcherType none` to avoid the watcher entirely.