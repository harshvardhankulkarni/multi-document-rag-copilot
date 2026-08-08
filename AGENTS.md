# AGENTS.md — Multi-Document RAG Copilot (P2)

## Project identity
A RAG (Retrieval-Augmented Generation) chat copilot. It answers questions
from a large document set with citations, and it scores its own answer
quality with RAGAS. Build this one after P5. It is Harsh's interview magnet
for GenAI roles: RAG is the standard question.

## Build status (2026-08-08)
- Documentation: complete (19 files).
- Data: READY. 16 public domain books in `data/corpus/`.
- Implementation: NOT STARTED. Build after P5 finishes.

## Data
- `data/corpus/` holds 16 Project Gutenberg books (public domain, ~8.4 MB total).
- Script: `scripts/download_corpus.py` fetches them.
- Data files are safe to commit (public domain).

## What is in this folder (file map)
| File | Role |
|---|---|
| AGENTS.md | This file, read first by any agent. |
| AI_MEMORY.md | Full project context for any AI tool: identity, why/who/when, data flows, pitfalls. |
| IDEA.md | The vision: what this project is, why it exists, who it serves. |
| ROADMAP.md | Milestones M1-M6, step by step. |
| LEARNING_JOURNEY.md | Beginner learning path with plain language. |
| SKILLS.md | Hermes skills to load during the build. |
| DATA_SOURCE.md | Where data comes from, why public domain. |
| Plan_Multi-Document-RAG-Copilot.md | Master build plan. |
| PRD.md / BRD.md | Product and business requirements. |
| TECHNICAL_DESIGN.md / API_SPEC.md | Design and interfaces. |
| TEST_PLAN.md | Manual validation steps. |
| USER_GUIDE.md | How this repo works. |
| DEPLOYMENT.md | Run steps and GitHub Pages. |
| data/corpus/ | 16 books. |
| scripts/download_corpus.py | Fetch the corpus. |
| docs/ | GSD standard docs (README, ARCHITECTURE, GETTING-STARTED, DEVELOPMENT, TESTING, CONFIGURATION). |

## Build rules
- State: OPENAI_API_KEY or your chosen LLM key in `.env`, never in the repo.
- Data stays public domain. No real internal docs, no client data.
- UI: 2 to 3 theme options, Harsh picks one, build that.
- Follow ROADMAP order. Confirm each checkpoint.
- 6 GSD docs, GitHub Pages, streamlit app at the end.

## Progress sheet (update after each session)
| Milestone | Status | Notes |
|---|---|---|
| M1 Setup + corpus | Pending | |
| M2 Chunking + embeddings | Pending | |
| M3 Retrieval (hybrid) | Pending | |
| M4 Rerank + citations | Pending | |
| M5 UI | Pending | |
| M6 Docs + GitHub | Pending | |

## Progress maintenance rule (CRITICAL)
After EVERY build session, update exactly 3 places:
1. This file's `Build status` + `Progress sheet`.
2. `ROADMAP.md` status tracker.
3. `AI_MEMORY.md` progress note at the top.
Then the next session resumes without asking questions twice.

## Companion files
- `../Learning-Journey-Overview.md` — 5-project ladder map.
- `../PROGRESS.md` — shared tracker.
- `../project-start-prompts.md` — copy-paste start prompts per project.