# Deployment Guide — Multi-Document RAG Copilot

## 1. Where the app runs

| Target | URL | What it is |
|---|---|---|
| Local | http://localhost:8501 | Full build: 16 books, upload, full index |
| Streamlit Cloud | (you create it) | Live demo, free tier: 16 books, upload, auto-built index |
| GitHub Pages | https://harshvardhankulkarni.github.io/multi-document-rag-copilot/ | Static project story: README + docs |

## 2. Local run

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # add keys: OPENROUTER_API_KEY, GEMINI_API_KEY, OPENAI_API_KEY
python scripts/download_corpus.py
streamlit run frontend/streamlit_app.py --server.fileWatcherType none
```

Locally the index builds from `data/corpus/` into `data/vectorstore/`.
The first run takes about a minute. Later runs reuse the store.

## 3. Why the cloud build is different

- Git ignores the vector index (`data/vectorstore/`, about 143MB). The cloud
  cannot ship it, so the app builds the index on first boot.
- The 16 Gutenberg books ARE committed (about 10MB total), so the cloud can
  build from them without downloading anything.
- Uploaded documents are ephemeral on the free tier: they live in the app's
  filesystem for the session and vanish on redeploy. Design demos around the
  16 books, or accept the ephemeral upload behaviour.

## 4. Deploy to Streamlit Cloud

1. Sign in at share.streamlit.io with your GitHub account.
2. New app, from existing repo: `harshvardhankulkarni/multi-document-rag-copilot`.
3. Branch `main`, main file `frontend/streamlit_app.py`.
4. Deploy. The build pulls requirements.txt exactly.
5. Settings, Secrets: add the same keys as `.env.example`:
   - `OPENROUTER_API_KEY`
   - `GEMINI_API_KEY`
   - `OPENAI_API_KEY` (optional, the account has 0 credits anyway)
6. The first visit builds the index. It takes about a minute and shows a
   spinner: "Building the vector index for the first time...".

Every git push to main redeploys the app automatically.

## 5. Notes and limits

- The LLM failover chain (OpenRouter -> Gemini -> OpenAI) works on the cloud.
  Set the same env keys in Settings, Secrets.
- Free models are rate limited (OpenRouter ~50/day, Gemini ~20/day per model).
  When one provider is capped the chain falls to the next. When all three are
  capped the app says so with each provider's real error. This is by design.
- The free Cloud tier sleeps after inactivity. First visit after sleep takes
  about 30 seconds to wake.
- The RAGAS evaluation suite runs locally only
  (`scripts/evaluate_ragas.py`). It is not part of the Streamlit app.