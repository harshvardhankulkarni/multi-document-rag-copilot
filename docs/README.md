# Multi-Document RAG Copilot

A chat assistant that answers questions from company documents with citations, evaluated for answer quality.

This is a demo-scope RAG (Retrieval-Augmented Generation) system. It ingests PDF, DOCX, and TXT files, chunks and embeds them, stores them in a local vector database, retrieves the most relevant chunks for each question, and generates a grounded answer with source citations. An evaluation suite scores faithfulness, answer relevancy, and retrieval precision.

## Features

- Upload PDF, DOCX, or TXT documents.
- Hybrid retrieval: BM25 keyword search plus vector search, fused.
- Optional reranking with Cohere Rerank.
- LLM answers with source and page citations.
- Streamlit chat and upload interface.
- RAGAS evaluation suite with logged metrics.

## Quick Start

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # add your OPENAI_API_KEY
streamlit run frontend/streamlit_app.py
```

Steps and details live in `GETTING-STARTED.md`.

## Documentation

Follow these in order. Each document targets a reader: a product owner, an engineer, a user, or an evaluator.

| Guide | Reader | Purpose |
|---|---|---|
| ARCHITECTURE.md | Engineer | System design and data flow |
| GETTING-STARTED.md | New user | Prerequisites, install, run |
| DEVELOPMENT.md | Maintainer | Code layout and dev workflow |
| TESTING.md | Engineer | Tests, checklist, eval |
| CONFIGURATION.md | Operator | Every config key |

## Repository Layout

```
app/            # ingest, retrieve, generate, chain
frontend/       # Streamlit UI
scripts/        # RAGAS eval runner
tests/          # retrieval tests
docs/           # project documentation
data/           # documents, vectorstore, eval (not committed)
```

## Example

Ingest a policy PDF, then ask the app a question:

```
Q: What is the refund policy for annual plans?
A: Annual plans refund within 30 days of purchase. [policy.pdf, page 3]
```

## Project Roadmap

The project ships six milestones: ingestion, retrieval, generation, UI, evaluation, and release. See `docs/DEVELOPMENT.md` and the plan file for the full timeline.

## License

Not set. Demo project for education and portfolio use.

## Contributing

Built for learning and portfolio. Feedback on the eval setup and retrieval tuning is welcome. Open an issue or a pull request.

## Author

Harsh Kulkarni. Built as a GenAI portfolio project.

## Repo

- https://github.com/harshvardhankulkarni/Multi-Document-RAG-Copilot
- Pages site: https://harshvardhankulkarni.github.io/Multi-Document-RAG-Copilot/