# GETTING-STARTED.md

Getting started guide for the Multi-Document RAG Copilot.

## 1. Prerequisites

- Python 3.11 or newer.
- An OpenAI API key from platform.openai.com. A small paid budget works.
- Sample documents. Use your own files or any public policy PDF.

## 2. Clone or Create the Project

```bash
git clone https://github.com/harshvardhankulkarni/Multi-Document-RAG-Copilot.git
cd Multi-Document-RAG-Copilot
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

This installs LangChain, OpenAI, ChromaDB, Streamlit, RAGAS, and the document parsers.

## 5. Configure Environment Variables

Create data folders:

```bash
mkdir -p data/documents data/vectorstore data/eval
```

Create a `.env` file at the project root:

```bash
cp .env.example .env
```

Open `.env` and add your OpenAI key. A minimal version:

```
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
VECTOR_STORE=./data/vectorstore
CHUNK_SIZE=800
CHUNK_OVERLAP=100
RETRIEVAL_K=4
TOP_K_RERANK=4
```

Optional for reranking:

```
CO_API_KEY=your-cohere-key
```

Never commit `.env`. It is ignored by git.

## 6. Run the App

```bash
streamlit run frontend/streamlit_app.py
```

A browser opens with the app. Streamlit shows the URL, usually `http://localhost:8501`.

## 7. Use the App

- Upload PDF, DOCX, or TXT files in the upload area.
- Wait for the ingestion finished message.
- Type a question in the chat box.
- Read the answer and its citations.

Data writes to `data/`. Nothing needs a running server.

## 8. Verify the Install

From the project root:

```bash
python -c "from app.retrieve import build_index; print('ok')"
```

With an API key in `.env`:

```bash
python -c "from app.chain import ask; print(ask('hello')['answer'])"
```

A working reply means the environment is ready.

## 9. Next Steps

Read `docs/DEVELOPMENT.md` to understand the code layout. Read `docs/TESTING.md` to run the tests and the eval. Read `docs/CONFIGURATION.md` for every setting.

## 10. Troubleshooting

Missing key: add `OPENAI_API_KEY` to `.env`. Run the command from the project root so it finds `.env`.

Import errors: the virtual environment is not active. Activate it and reinstall.

Empty corpus: ingest documents before asking questions.

Slow first run: embedding and first LLM calls take longer than later ones.