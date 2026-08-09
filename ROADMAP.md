# Roadmap — Multi-Document RAG Copilot (P2)

**How to use this file.** This is your step by step guide. It tells you what to do next and how your AI agent guides you. Read AI_MEMORY.md first. Then follow these steps one at a time.

Each step ends with a checkpoint. Do not move to the next step until the checkpoint passes.

---

## Level 1 — Basics before you build

**Goal.** Learn the core ideas so code makes sense.

| Step | What you do | How your agent guides you |
|---|---|---|
| 1.1 | Learn what RAG is | Agent explains retrieval and generation and why they combine |
| 1.2 | Learn what embeddings are | Agent explains how text becomes numbers |
| 1.3 | Learn what a vector store is | Agent explains ChromaDB and similarity search |
| 1.4 | Learn what chunking is | Agent explains chunk size and overlap with an example |
| 1.5 | Learn what grounding and hallucination are | Agent explains grounded answers and why they matter |

**Checkpoint.** You explain to the agent what RAG, an embedding, and a chunk are. If you cannot, repeat the step.

## Level 2 — Setup and document ingestion

| Step | What | How your agent guides you |
|---|---|---|
| 2.1 | Create venv and install requirements | Agent runs commands with you, explains each |
| 2.2 | Add a sample PDF to data/documents | Agent helps you get a safe sample file |
| 2.3 | Build ingest.py | Loads, chunks, embeds, stores to Chroma. Agent writes it with you |
| 2.4 | Run it and confirm chunks stored | Agent tests and shows the expected output |

**Checkpoint.** You run ingest and see chunks in the vector store.

## Level 3 — Retrieval and generation

| Step | What | How your agent guides you |
|---|---|---|
| 3.1 | Build retrieve.py with hybrid retrieval | Agent explains BM25 + vector and why hybrid wins |
| 3.2 | Add the optional reranker | Agent explains re-ranking |
| 3.3 | Build generate.py with citations | Agent writes the grounded answer prompt with you |
| 3.4 | Wire pipeline end to end | Agent runs it on a sample question |

**Checkpoint.** A question returns a cited answer from the sample doc.

## Level 4 — UI (theme chosen by you)

| Step | What | How your agent guides you |
|---|---|---|
| 4.1 | Agent shows you 2-3 theme options | UI agents build each option as a page |
| 4.2 | You pick a theme | Agent builds only what you choose |
| 4.3 | Build the Streamlit upload + chat | Agent wires file upload, ingest trigger, chat, citations |

**Checkpoint.** You run the app, upload a doc, and get a cited answer.

## Level 5 — Evaluate and finalize

| Step | What | How your agent guides you |
|---|---|---|
| 5.1 | Build the RAGAS evaluation script | Agent explains faithfulness and relevancy |
| 5.2 | Create an eval set of 10-20 questions | Agent helps you write questions with ground truth |
| 5.3 | Run eval and record scores | Agent logs results |
| 5.4 | Write the 6 GSD docs and push to GitHub | Agent follows the plan standard, enables Pages |

**Checkpoint.** The repo is on GitHub, Pages works, and you have measured eval scores.

## How to ask help

Say exactly what blocks you. For example:
- "I'm stuck on 3.1, retrieval returns nothing."
- "Explain chunking again in one paragraph."
- "Which step comes next?"

Your agent asks you questions when a step is not clear and keeps the pace to your learning.

## Status tracker

| Step | Status | Notes |
|---|---|---|
| Level 1 basics | Done | Checkpoint passed: RAG, embeddings, vector store, chunking, grounding |
| 2.1 venv + requirements | Done | venv 3.11.15, 9 pkgs, PYTHONPATH leak fixed (env -u PYTHONPATH) |
| 2.2 corpus ready | Done | 16 books in data/corpus/; Tess ID fixed 1080 -> 110 |
| 2.3 ingest | Done | app/ingest.py: 16,364 chunks in Chroma |
| 2.4 checkpoint | Done | vectorstore count + query verified, Tess text real |
| 3.1 hybrid retrieval | Done | app/retrieve.py BM25 + vector fused, RRF |
| 3.2 reranker (optional) | Skipped | Not built; Cohere key not in env |
| 3.3 generate + citations | Done | app/generate.py grounded LLM with retries, 429 fallback |
| 3.4 chain + checkpoint | Done | app/chain.py end-to-end, live answers with citations |
| 4.1-4.3 UI | Done | Linear theme picked; build + upload + chat + citations, AppTest checked |
| 5.1 RAGAS eval script | Done | scripts/evaluate_ragas.py: Faithfulness + AnswerRelevancy, judge via Gemini OpenAI-compatible client |
| 5.2 eval set | Done | scripts/eval_set.json: 15 questions with ground truth across the 16 books |
| 5.3 run eval + record | Blocked today | Script runs clean; all free quotas exhausted (OpenRouter 50/day, Gemini 20/day per model, OpenAI 0 credits). Skip logic reports blocked Qs; rerun tomorrow or add credits |
| 5.4 docs + push + Pages | Partial | 6 GSD docs rewritten to real build; push + Pages pending |