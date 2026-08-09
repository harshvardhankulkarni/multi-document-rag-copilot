# GETTING-STARTED.md

Getting started guide for the Multi-Document RAG Copilot.

## 1. Prerequisites

- Python 3.11 or newer.
- At least one LLM API key. The free options:
  - OpenRouter key (https://openrouter.ai) — free tier, about 50 requests/day.
  - Google AI Studio key (https://aistudio.google.com/apikey) — free tier, no daily cap for demo use.
  - OpenAI key — cheapest model `gpt-4o-mini`, but the account needs credits.

The app tries providers in order and falls back automatically, so one working key is enough.

## 2. Clone the Project

```bash
git clone https://github.com/harshvardhankulkarni/multi-document-rag-copilot.git
cd multi-document-rag-copilot
```

## 3. Set Up a Virtual Environment

```bash
python -m venv venv
```

Activate it.

On Windows:

```bash
venv\Scripts\activate
```

On macOS or Linux:

```bash
source venv/bin/activate
```

Your shell prompt shows the environment name when active.

## 4. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs the RAG stack (ChromaDB, sentence-transformers, rank_bm25), the LLM client libraries (openai, langchain-openai), Streamlit, and RAGAS.

## 5. Configure Environment Variables

Create a `.env` file at the project root:

```bash
cp .env.example .env
```

Open `.env` and add at least the OpenRouter key. Fill Gemini for a capped-free backup or OpenAI for the paid option.

## 6. Build the Corpus and Index

```bash
python scripts/download_corpus.py
```

This downloads 16 public-domain books into `data/corpus/`. Then ingest them once (this also happens lazily on first chat):

```bash
python -c "from app.chain import answer_question; print(answer_question('Who is Tess Durbeyfield?')['answer'])"
```

The vector index lands in `data/vectorstore/` (~16,364 chunks).

## 7. Run the App

```bash
streamlit run frontend/streamlit_app.py
```

A browser opens with the app, usually at http://localhost:8501.

Troubleshoot the Streamlit file watcher on machines with heavy ML packages:

```bash
streamlit run frontend/streamlit_app.py --server.fileWatcherType none
```

## 8. Use the App

- Open the chat tab and ask a question about any of the 16 books.
- Read the answer and the citation pills under it.
- The upload tab stores new PDF, DOCX, or TXT files and re-ingests them; after re-ingestion the new content is searchable too.

## 9. Verify the Install

With an API key in `.env`:

```bash
python -c "from app.chain import answer_question; print(answer_question('What does Captain Ahab want from the white whale?')['answer'])"
```

A working cited reply means the environment is ready. The provider line printed shows which API answered.

## 10. Run the Evaluation

```bash
python scripts/evaluate_ragas.py
```

Scores 15 questions on faithfulness and answer relevance. Results land in `data/eval/`. Details in `TESTING.md`.

## 11. Next Steps

Read `docs/DEVELOPMENT.md` for the code layout. Read `docs/TESTING.md` to run the tests and eval. Read `docs/CONFIGURATION.md` for every setting.

## 12. Troubleshooting

Missing key: add at least `OPENROUTER_API_KEY` to `.env`. Run commands from the project root so `.env` is found.

Import errors: the virtual environment is not active. Activate it and reinstall.

Empty corpus: run `scripts/download_corpus.py`, then re-ingest.

Rate limit messages: OpenRouter free tier caps at 50/day. The chain falls to Gemini automatically; it resets daily.

Slow first run: the embedder downloads once (~100 MB), later runs are local.