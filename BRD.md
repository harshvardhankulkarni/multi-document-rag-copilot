# BRD.md

Business Requirements Document for the Multi-Document RAG Copilot.

## 1. Executive Summary

The Multi-Document RAG Copilot is a chat assistant that answers questions from company documents with citations. It ingests PDF, DOCX, and TXT files, chunks and embeds them, stores them in a local vector database, retrieves the most relevant chunks for each question, and generates a grounded answer from an LLM.

The project proves the full RAG lifecycle with measurable quality. An evaluation suite scores the pipeline on faithfulness, answer relevancy, and retrieval precision. The deliverable is a working demo, a professional GitHub repo, and a GitHub Pages site that Harsh shows to recruiters.

## 2. Business Problem

Teams hold answers inside large document sets: policies, research reports, legal agreements, support wikis. Reading them takes hours. Searching them with keywords misses meaning. A person who asks a question wants a direct answer plus the source it came from, not a file dump.

Most RAG demos in the job market stop at "it answers questions". They do not measure whether the answers are correct or grounded. That gap is the opportunity. A system with scored, cited answers proves the candidate understands retrieval quality, evaluation, and production concerns.

## 3. Stakeholders

| Stakeholder | Interest |
|---|---|
| Knowledge workers (support, legal, research, operations) | Fast answers from documents without reading everything |
| Demo users | Upload documents, ask questions, see citations |
| Harsh (owner) | A scored RAG project for interviews and the resume |
| Recruiters and interviewers | Evidence of RAG skills, evaluation practice, clean engineering |
| AI co-pilots (future agents) | Clear docs so the project continues without re-discovery |

## 4. Goals

1. Demonstrate the full RAG pipeline: ingestion, embedding, retrieval, generation.
2. Show hybrid retrieval (semantic + keyword) with reranking.
3. Include an evaluation suite so quality is reported with metrics, not opinions.
4. Ship a professional GSD-standard GitHub repo and Pages site.

## 5. Success Metrics

| Metric | Target | How to measure |
|---|---|---|
| Answer quality | Faithfulness score above 0.8 | RAGAS eval run on 10 to 20 questions |
| Answer relevancy | Relevancy score above 0.8 | RAGAS eval run |
| Grounded answers | Every answer carries source citations | Manual check of chat output |
| Retrieval precision | Relevant chunks in the top 4 | RAGAS context precision, manual spot checks |
| Setup time | New machine runs in under 15 minutes | Follow GETTING-STARTED.md on a clean machine |
| Interview readiness | Harsh explains hybrid retrieval and evals without notes | Mock interview practice |

## 6. Scope

### In scope

- Ingestion of PDF, DOCX, and TXT documents.
- Text chunking with configurable size and overlap.
- Embedding with OpenAI text-embedding-3-small.
- ChromaDB vector store with chunk, embedding, and metadata.
- Hybrid retrieval: BM25 keyword search + vector search, fused.
- Optional reranking with Cohere Rerank.
- LLM generation with source citations.
- Streamlit UI for document upload and chat.
- RAGAS evaluation suite with logged results.
- GSD-standard docs, GitHub push, Pages site.

### Out of scope

- Distributed or cloud-scale vector databases.
- Streaming UI complexity.
- Authentication and multi-user accounts.
- Document versioning and permissions.
- Cloud deployment (demo runs locally).
- OCR for scanned images (plain text extraction only).

## 7. Business Rules

- Every generated answer must include source citations when the context supports an answer.
- If the retrieved chunks do not contain the answer, the system states that instead of guessing.
- The OpenAI API key lives in `.env`, never in the repo.
- `data/vectorstore` and `data/documents` are never committed.
- The demo is framed as demo-scope RAG on a sample corpus.
- Chunk size starts at 800 characters with 100 characters overlap.
- Retrieval returns the top 4 chunks by default.

## 8. Constraints

- Python 3.11+ only.
- OpenAI API costs apply for generation, embeddings, and evaluation. Budget for a small eval set of 10 to 20 questions.
- Local ChromaDB only, no cluster mode.
- Cohere reranking needs a Cohere API key and is optional.
- The UI theme is decided at build time by Harsh from 2 to 3 presented options.

## 9. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| API cost overrun during evaluation | Budget pressure | Small eval set, cache results, log every run |
| Hallucinated answers without citations | Loss of trust in the demo | Grounded prompt, citation requirement, faithfulness eval |
| Poor retrieval on a hard query | Wrong answers | Hybrid retrieval, reranking, chunk tuning |
| Secret leaked to GitHub | Key abuse | .gitignore for .env, commit .env.example only, revoke key if leaked |
| Scope creep into cloud or auth features | Delay | Out of scope list enforced, demo stays local |

## 10. Acceptance Criteria

The project is done when:

- A test PDF ingests into ChromaDB and chunks are queryable.
- A sample question returns relevant chunks through hybrid retrieval.
- The pipeline answers with source citations.
- The Streamlit app accepts uploads and answers chat questions in the browser.
- The eval script outputs faithfulness, relevancy, and retrieval metrics.
- All 6 GSD docs exist in `docs/`.
- The repo is pushed to GitHub and Pages is live.
