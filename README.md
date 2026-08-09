# Multi-Document RAG Copilot

A chat assistant that answers questions from a large document set with citations, evaluated for answer quality.

This is a RAG (Retrieval-Augmented Generation) system. It ingests public-domain books, chunks and embeds them locally, stores them in ChromaDB, retrieves relevant chunks with hybrid search, and generates grounded answers with source citations. A RAGAS evaluation suite scores faithfulness and answer relevance.

## Features

- 16 public-domain books in the corpus (Project Gutenberg).
- Hybrid retrieval: BM25 keyword search plus vector search, fused with reciprocal rank fusion.
- Local embeddings (`all-MiniLM-L6-v2`): no embedding API cost, offline after first load.
- 3-provider LLM failover: OpenRouter (free) -> Gemini (free) -> OpenAI (paid). The app answers even when one provider hits a daily cap, and shows each provider's real error only when all three fail.
- Cited answers with `[source]` markers.
- Streamlit chat and upload interface.
- RAGAS evaluation suite with logged metrics.
- Vector store runs locally; no server needed.

## Quick Start

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # add at least an OpenRouter key
python scripts/download_corpus.py
streamlit run frontend/streamlit_app.py --server.fileWatcherType none
```

Steps and details live in `docs/GETTING-STARTED.md`.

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
scripts/        # corpus downloader, eval set, RAGAS runner
docs/           # project documentation
assets/         # visual architecture diagram
data/           # corpus, vectorstore, eval (not committed)
```

## Example

After ingesting the corpus, ask:

```
Q: What does Captain Ahab want from the white whale?
A: Revenge. The white whale took his leg, and Ahab hunts Moby Dick
   to destroy it. [gutenberg-moby-dick.txt]
```

## Evaluation

`scripts/evaluate_ragas.py` runs 15 fixed questions with human ground truth through RAGAS. Two metrics:

- Faithfulness: does the answer stay inside the retrieved chunks?
- Answer relevance: does the answer address the question?

Results log to `data/eval/`. See `docs/TESTING.md`.

## Project Roadmap

M1 corpus, M2 chunking + embeddings, M3 hybrid retrieval, M4 generation with citations, M5 UI, M6 RAGAS evaluation, M7 release. Full detail in `ROADMAP.md` and `docs/DEVELOPMENT.md`.

## License

Not set. Demo project for education and portfolio use.

## Contributing

Built for learning and portfolio. Feedback on the eval setup and retrieval tuning is welcome. Open an issue or a pull request.

## Author

Harsh Kulkarni. Built as a GenAI portfolio project.

## Repo

- https://github.com/harshvardhankulkarni/multi-document-rag-copilot
- Pages site: https://harshvardhankulkarni.github.io/multi-document-rag-copilot/