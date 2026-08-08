# SKILLS.md

Hermes skills to load while building the Multi-Document RAG Copilot, and what each one gives you.

Load a skill with the skill loader in Hermes before you start the related milestone. Each skill below maps to a concrete part of the build.

## 1. rag-pipelines

What it is: a skill for RAG systems built with embeddings, vector stores, and retrieval.

Why use it: this project is a RAG system end to end. The skill covers the exact parts you build: document ingestion, chunking, embeddings, vector stores, retrieval, and generation. Load it before M1 and keep it open through M5. It keeps the steps and proven patterns consistent so you do not reinvent the pipeline.

## 2. huggingface-hub

What it is: a skill for finding and using models and datasets with the Hugging Face tool.

Why use it: you need sample documents and possibly a swap-in embedding model for tests. The huggingface tool finds datasets you can download as test corpora. It also helps if you compare the OpenAI embedding model against an open model later. Load it at M1 when you pick sample documents and again at M5 when you build the eval dataset.

## 3. architecture-diagram

What it is: a skill for making dark-themed SVG architecture and infrastructure diagrams as HTML.

Why use it: the project needs a diagram showing documents to chunker to embeddings to ChromaDB to hybrid retrieval to rerank to LLM to cited answer. That diagram lives at `assets/architecture-diagram.html`. Load this skill before you build the diagram in M6. The skill shows the working pattern for the diagram, and the actual HTML for this project already exists at `assets/architecture-diagram.html`.

## 4. claude-design

What it is: a skill for designing one-off HTML artifacts such as landing pages, decks, and prototypes.

Why use it: the UI milestone presents 2 to 3 distinct UI options as HTML pages. Harsh picks one. claude-design helps you build those prototype pages fast and with good structure. Load it at M4.

## 5. popular-web-designs

What it is: a skill that catalogs real design systems from companies like Stripe and Linear as reusable HTML and CSS.

Why use it: the UI milestone needs distinct theme options. This skill gives you proven design systems to borrow from, so the choices look professional instead of homemade. Use it together with claude-design at M4 to produce the theme options.

## 6. Other Skills to Reach For

- plan: write a build plan into the plans folder before the coding session. Not strictly required, useful for big sessions.
- systematic-debugging: use it when a retrieval or generation bug appears. It walks a four-phase root cause method instead of guessing.
- test-driven-development: apply it at M2 and M5, where tests are part of the milestone (`tests/test_retrieval.py`, the eval runner).

## 7. Skill Workflow by Milestone

| Milestone | Skills |
|---|---|
| M1 ingestion | rag-pipelines, huggingface-hub |
| M2 retrieval | rag-pipelines, huggingface-hub |
| M3 generation | rag-pipelines |
| M4 UI | claude-design, popular-web-designs |
| M5 evaluation | rag-pipelines, huggingface-hub |
| M6 docs + diagram | architecture-diagram |

## 8. UI Theme Rule

Each project ships its own unique UI. No shared favicon, index.html, or dark theme. At the UI milestone, present 2 to 3 theme options to Harsh. He picks one. Build only the chosen theme, defaulting to a document-reader + chat surface unless he overrides it.