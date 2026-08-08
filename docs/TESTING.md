# TESTING.md

Testing guide for the Multi-Document RAG Copilot.

## 1. Automated Tests

The retrieval test lives in `tests/test_retrieval.py`. Run it:

```bash
python -m pytest tests/ -v
```

Write tests for any new retrieval or fusing logic. Keep the eval runner scripted so scores are reproducible.

## 2. Evaluation

The quality eval uses RAGAS. Create an eval dataset at `data/eval/questions.json` with columns `question`, `answer`, `ground_truth`, `contexts`. Use 10 to 20 questions to control API cost.

Run:

```bash
python scripts/evaluate.py --dataset data/eval/questions.json
```

The script scores and logs:

- Faithfulness: does the answer stay grounded in the chunks?
- Answer relevancy: does the answer match the question?
- Context precision: do the retrieved chunks support the answer?

Results write to `data/eval/` with a timestamp.

## 3. Manual Validation Checklist

Run this before closing a milestone.

- [ ] `ingest.py` builds a Chroma DB from a test PDF
- [ ] Chunks carry source and page metadata
- [ ] `retrieve.py` returns relevant chunks for a sample query
- [ ] BM25 finds an exact-term match that vector search misses
- [ ] Rerank reorders results when `CO_API_KEY` is set
- [ ] Pipeline answers with citations
- [ ] Pipeline says not found when the corpus lacks the answer
- [ ] Streamlit upload + chat works in the browser
- [ ] Chat answer shows source and page citations
- [ ] Eval script outputs measurable metrics
- [ ] Eval results log to `data/eval/`
- [ ] Fresh clone runs with `GETTING-STARTED.md` under 15 minutes

## 4. Test Case Table

| ID | Area | Steps | Expected |
|---|---|---|---|
| TC01 | Ingest | Run ingest on a PDF | Chunk count above zero |
| TC02 | Ingest | Inspect ChromaDB | Chunks have source and page |
| TC03 | Ingest | Ingest a DOCX | Stored without error |
| TC04 | Ingest | Ingest unsupported file | Clear `ValueError` |
| TC05 | Chunking | Print chunk lengths | Near configured size, overlap present |
| TC06 | Retrieval | Query a known term | Top 4 include the relevant section |
| TC07 | Retrieval | Query an exact term | BM25 surfaces the exact match |
| TC08 | Retrieval | Query a paraphrase | Vector surfaces the semantic match |
| TC09 | Fusion | Inspect fused list | No duplicates, ranked |
| TC10 | Rerank | Enable key, rerun | Top_k respected |
| TC11 | Rerank | Disable key, rerun | Fused list returned, no crash |
| TC12 | Generation | Ask an in-corpus question | Answer cites source and page |
| TC13 | Generation | Ask an out-of-corpus question | States info not found |
| TC14 | Chain | Call ask twice | Both return citations |
| TC15 | UI | Launch the app | Loads without error |
| TC16 | UI | Upload a PDF | Saves, ingestion runs |
| TC17 | UI | Ask in chat | Answer with citations renders |
| TC18 | UI | Ask with empty corpus | Friendly empty message |
| TC19 | Eval | Run evaluate script | Three metrics print |
| TC20 | Eval | Open log file | Timestamped results exist |
| TC21 | Config | Remove API key, run app | Clear missing-key message |
| TC22 | Config | Change chunk size, re-ingest | New size takes effect |
| TC23 | Repo | Fresh clone, follow guide | Runs under 15 minutes |
| TC24 | Repo | Inspect .gitignore | Env and data folders ignored |

## 5. Reporting a Failure

Record the test id, the exact command or UI step, the observed output, and the expected output. Fix the code, rerun the test, and mark it passed only when observed matches expected.

## 6. Cost Control

Every eval run calls the OpenAI API and costs tokens. Keep the eval set to 10 to 20 questions. Log results so you do not rerun identical work.