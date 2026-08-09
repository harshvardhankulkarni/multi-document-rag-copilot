# CONFIGURATION.md

Configuration reference for the Multi-Document RAG Copilot.

All settings live in a `.env` file at the project root. The committed template is `.env.example`. Copy it and fill in your secrets.

```bash
cp .env.example .env
```

## 1. Provider Keys

The app tries providers in this order: OpenRouter, then Gemini, then OpenAI. A provider fails only when its key is missing, its quota is spent, or its API errors. On failure the app logs the real error and tries the next provider. If all three fail, the answer shows each provider's error in order.

| Key | Example | Purpose |
|---|---|---|
| OPENROUTER_API_KEY | sk-or-v1-... | OpenRouter free tier. ~50 free requests/day, resets daily |
| OPENROUTER_MODEL | openai/gpt-oss-20b:free | Free model on OpenRouter |
| OPENROUTER_BASE_URL | https://openrouter.ai/api/v1 | Endpoint, fixed |
| GEMINI_API_KEY | AQ.... | Google AI Studio, genuinely free tier |
| GEMINI_MODEL | gemini-2.5-flash | Gemini model, free tier |
| GEMINI_BASE_URL | https://generativelanguage.googleapis.com/v1beta/openai/ | OpenAI-compatible Google endpoint |
| OPENAI_API_KEY | sk-proj-... | OpenAI. No free tier; the account needs credits |
| OPENAI_MODEL | gpt-4o-mini | Cheap model. Only answers when the account has billing |
| OPENAI_BASE_URL | https://api.openai.com/v1 | Endpoint, fixed |

## 2. Embedding and Vector Config

| Key | Default | Purpose |
|---|---|---|
| EMBEDDING_MODEL | all-MiniLM-L6-v2 | Local embedding model. Downloaded once from Hugging Face, then offline |
| VECTOR_STORE | ./data/vectorstore | Path for the ChromaDB files |

## 3. Chunking Config

| Key | Default | Purpose |
|---|---|---|
| CHUNK_SIZE | 800 | Characters per chunk. Change it, then re-ingest; the stored index reflects the old size |
| CHUNK_OVERLAP | 100 | Characters shared between adjacent chunks. Keeps sentences intact across splits |

## 4. Retrieval Config

| Key | Default | Purpose |
|---|---|---|
| RETRIEVAL_K | 4 | Number of chunks fed to the LLM per question |

## 5. Data Folder Config

| Folder | Purpose | Committed |
|---|---|---|
| data/corpus | Downloaded Gutenberg books | No |
| data/vectorstore | ChromaDB index | No |
| data/processed | Reserved for intermediate files | No |
| data/eval | RAGAS evaluation results | No |

All of `data/` is in `.gitignore`.

## 6. Full Example

```
OPENROUTER_API_KEY=«redacted:sk-or-v1-…»
OPENROUTER_MODEL=openai/gpt-oss-20b:free
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

GEMINI_API_KEY=«redacted: AQ…»
GEMINI_MODEL=gemini-2.5-flash
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/

OPENAI_API_KEY=«redacted: sk-proj-…»
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=https://api.openai.com/v1

EMBEDDING_MODEL=all-MiniLM-L6-v2
VECTOR_STORE=./data/vectorstore
CHUNK_SIZE=800
CHUNK_OVERLAP=100
RETRIEVAL_K=4
```

## 7. Rules

- Never commit `.env`.
- End the `.env` file with a newline. python-dotenv skips a last line without one.
- After changing chunk settings, re-ingest the documents.
- `.env.example` matches the real keys and is safe to commit.
- Only one provider key (OpenRouter) is required to run. The other two are optional failovers: with Gemini alone the app answers with no caps; with OpenAI alone the app requires a funded account.