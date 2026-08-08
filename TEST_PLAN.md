# TEST_PLAN.md

Test plan for the Multi-Document RAG Copilot.

## 1. Test Strategy

Test each milestone as it lands, then run the full checklist before the GitHub push in M6. Manual checks cover the UI flow. Automated checks cover retrieval and the eval runner. Every failed check blocks the next milestone.

## 2. Manual Validation Checklist

Run these before closing each milestone.

- [ ] `ingest.py` builds a Chroma DB from a test PDF
- [ ] Chunks carry source and page metadata
- [ ] `retrieve.py` returns relevant chunks for a sample query
- [ ] BM25 finds an exact-term match that vector search misses
- [ ] Rerank reorders results when `CO_API_KEY` is set
- [ ] Pipeline answers with citations
- [ ] Pipeline says "not found" when the corpus lacks the answer
- [ ] Streamlit upload + chat works in the browser
- [ ] Chat answer shows source and page citations
- [ ] Eval script outputs measurable metrics
- [ ] Eval results log to `data/eval/`
- [ ] Fresh clone runs with GETTING-STARTED.md in under 15 minutes

## 3. Test Case Table

| ID | Area | Steps | Expected result |
|---|---|---|---|
| TC01 | Ingest | Run `ingest_documents(["data/documents/policy.pdf"])` | Returns chunk count greater than zero |
| TC02 | Ingest | Check ChromaDB contents | Chunks exist with `source` and `page` metadata |
| TC03 | Ingest | Ingest a DOCX file | Chunks stored without error |
| TC04 | Ingest | Ingest an unsupported file type | Clear `ValueError` message |
| TC05 | Chunking | Print chunk lengths | Lengths near the configured size, overlap present at boundaries |
| TC06 | Retrieval | Query "refund policy" on a corpus that contains it | Top 4 results include the refund section |
| TC07 | Retrieval | Query an exact term like "SLA 99.9" | BM25 contribution surfaces the exact-match chunk |
| TC08 | Retrieval | Query a paraphrase with no shared keywords | Vector contribution surfaces the semantically similar chunk |
| TC09 | Fusion | Inspect fused results | No duplicate chunks, ranked order |
| TC10 | Rerank | Enable `CO_API_KEY`, rerun query | Order changes or stays consistent, top_k respected |
| TC11 | Rerank | Remove `CO_API_KEY`, rerun query | Fused list returned unchanged, no crash |
| TC12 | Generation | Ask a question answered by the corpus | Answer cites `[source, page]` per claim |
| TC13 | Generation | Ask a question outside the corpus | Answer states the info is not in the documents |
| TC14 | Chain | Call `ask("...")` twice | Both answers return with citations |
| TC15 | UI | Launch `streamlit run frontend/streamlit_app.py` | App loads without errors |
| TC16 | UI | Upload a PDF in the browser | File saves to `data/documents`, ingestion runs |
| TC17 | UI | Ask a question in chat | Answer renders with citations below it |
| TC18 | UI | Ask without ingesting anything | Friendly message about an empty corpus |
| TC19 | Eval | Run `python scripts/evaluate.py` | Faithfulness, relevancy, precision scores print |
| TC20 | Eval | Open the log file in `data/eval/` | Timestamped result file exists |
| TC21 | Config | Remove `OPENAI_API_KEY` from `.env`, run app | Clear startup message about the missing key |
| TC22 | Config | Set `CHUNK_SIZE=400`, re-ingest, query | New chunk lengths take effect |
| TC23 | Repo | Clone the repo fresh, follow GETTING-STARTED.md | App runs in under 15 minutes |
| TC24 | Repo | Check `.gitignore` | `.env`, `data/vectorstore`, `data/documents` ignored |

## 4. Sample Evaluation Questions

Build the eval dataset in `data/eval/questions.json`. Use 10 to 20 questions. Every question needs a ground-truth answer and the context chunks that support it. Examples for a policy corpus:

1. What is the refund policy for annual plans?
2. How many days of paid leave does a new employee get?
3. What is the SLA for critical incidents?
4. Who approves expenses above 50,000 rupees?
5. What happens to unused leave at year end?
6. Which documents are required for a transfer request?
7. What is the dress code for client sites?
8. How are remote work requests processed?
9. What is the notice period for resignation?
10. Which team owns data access requests?

Add 5 to 10 harder questions that test retrieval precision, such as questions with synonyms or exact terms the corpus spells out in full.

## 5. How to Report a Failure

Record the test id, the exact command or UI step, the observed output, and the expected output. Fix the code, rerun the test, and mark it passed only when the observed output matches the expected output.
