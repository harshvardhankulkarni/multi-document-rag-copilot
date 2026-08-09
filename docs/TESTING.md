# TESTING.md

Testing guide for the Multi-Document RAG Copilot.

## 1. Smoke Tests

The pipeline ships without a pytest suite; verification is scripted and reproducible. Run each from the project root with the venv active.

Retrieval smoke test — exact term and paraphrase both hit:

```bash
python -c "from app.retrieve import HybridRetriever; r = HybridRetriever(); print([h['source'] for h in r.hybrid_search('Moby Dick')])"
```

Full-chain smoke test (3 questions, real citations):

```bash
python -c "from app.chain import main; main()"
```

Expected: each question prints an answer plus `[source]` citations, and the `PROVIDER:` line shows which API answered.

Failover test — force one provider to fail to confirm the chain moves on:

```bash
GEMINI_API_KEY= python -c "from app.chain import answer_question; print(answer_question('Who is Tess Durbeyfield?')['answer'])"
```

With GEMINI_API_KEY emptied, the answer must still appear (via OpenAI or with the all-fail error list if all are disabled).

UI test — headless Streamlit AppTest, run from the repo root:

```bash
python -c "from streamlit.testing.v1 import AppTest; at = AppTest.from_file('frontend/streamlit_app.py').run(timeout=360); assert not at.exception; print('UI OK')"
```

## 2. RAGAS Evaluation

The quality eval uses RAGAS 0.4.3. The eval set is fixed at 15 questions with human ground truth in `scripts/eval_set.json`.

Run:

```bash
python scripts/evaluate_ragas.py
```

The script scores each question and logs:

- Faithfulness: does the answer stay grounded in the retrieved chunks? The judge LLM checks each claim against the context.
- Answer relevance (AnswerRelevancy): does the answer actually address the question?

Mean scores print at the end. Results write to `data/eval/ragas_results.csv` and `ragas_results.json`.

The judge LLM is the same OpenAI-compatible chain as generation, defaulting to Gemini free.

## 3. Manual Validation Checklist

- [ ] `data/corpus/` holds 16 books after `scripts/download_corpus.py`
- [ ] Chroma holds ~16,364 chunks (query prints sources)
- [ ] BM25 finds an exact-term match (e.g. "Moby Dick")
- [ ] Vector finds a paraphrase match
- [ ] RRF fusion returns no duplicate chunk text in top-4
- [ ] Pipeline answers with `[source]` citations
- [ ] Provider chain falls back when one key is emptied
- [ ] All-fail path shows each provider's real error
- [ ] Streamlit chat renders answers with citation pills
- [ ] Upload tab re-ingests a new file and the new content is searchable
- [ ] Eval script prints and logs metrics to `data/eval/`
- [ ] Fresh clone runs with `GETTING-STARTED.md` under 15 minutes

## 4. Test Case Table

| ID | Area | Steps | Expected |
|---|---|---|---|
| TC01 | Corpus | Run download script | 16 books in data/corpus |
| TC02 | Index | Query a known term | Sources match the book |
| TC03 | Retrieval | Query an exact term | BM25 surfaces the exact match |
| TC04 | Retrieval | Query a paraphrase | Vector surfaces the semantic match |
| TC05 | Fusion | Inspect top-4 | No duplicates |
| TC06 | Generation | Ask an in-corpus question | Answer cites source |
| TC07 | Generation | Fail OpenRouter (daily cap) | Gemini answers, no error |
| TC08 | Generation | Empty all keys | Clear per-provider errors |
| TC09 | UI | Launch the app | Loads without exception |
| TC10 | UI | Ask in chat | Answer with citations renders |
| TC11 | Eval | Run evaluate_ragas.py | Two metrics print, CSV logged |
| TC12 | Config | Remove API key, run | Missing-key message in error list |
| TC13 | Repo | Fresh clone, follow guide | Runs under 15 minutes |
| TC14 | Repo | Inspect .gitignore | Env, corpus, vectorstore, eval ignored |

## 5. Reporting a Failure

Record the test id, the exact command or UI step, the observed output, and the expected output. Fix the code, rerun, and mark passed only when observed matches expected.

## 6. Cost Control

The eval makes one chain call per question plus two LLM-judged metric scores per question (15 questions = ~45 LLM calls). Since the judge defaults to Gemini free and OpenRouter falls over to it, a full eval run costs nothing on the free tiers.