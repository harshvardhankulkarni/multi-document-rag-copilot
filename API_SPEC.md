# API_SPEC.md

Interface specification for the Multi-Document RAG Copilot.

This project has no HTTP API. It runs as a local Streamlit app. The interfaces below are the internal Python function contracts between modules. An optional FastAPI wrapper is described at the end for interview demos or API-style questions.

## 1. Typed Result Models

All functions return pydantic models so the data flow is typed and testable.

### Chunk

| Field | Type | Meaning |
|---|---|---|
| chunk_id | str | Unique id for the chunk |
| text | str | Chunk text |
| source | str | Source filename |
| page | int | Source page number |
| metadata | dict | Extra metadata |

### RetrievalResult

| Field | Type | Meaning |
|---|---|---|
| chunk | Chunk | The retrieved chunk |
| score | float | Fusion score |

### Answer

| Field | Type | Meaning |
|---|---|---|
| question | str | The user question |
| answer | str | Generated answer text |
| citations | list[Citation] | Sources used |
| retrieved_chunks | list[Chunk] | Chunks fed to the LLM |

### Citation

| Field | Type | Meaning |
|---|---|---|
| source | str | Source filename |
| page | int | Source page number |
| text | str | Supporting text |

## 2. app/ingest.py

### load_documents(paths: list[str]) -> list[Document]

Loads files into LangChain documents.

- Input: list of file paths. Supported: .pdf, .docx, .txt.
- Output: list of documents with `page_content` and metadata.
- Raises: `ValueError` for unsupported file types.

Example:

```python
from app.ingest import load_documents

docs = load_documents(["data/documents/policy.pdf"])
print(len(docs))  # number of pages or sections extracted
```

### chunk_text(text: str) -> list[Chunk]

Splits text into overlapping chunks.

- Input: raw text.
- Output: list of chunks. Size and overlap come from `.env` (default 800 and 100).
- Uses: recursive character splitting.

Example:

```python
from app.ingest import chunk_text

chunks = chunk_text(docs[0].page_content)
print(chunks[0].text[:50])
```

### embed_and_store(chunks: list[Chunk]) -> None

Embeds chunks and stores them in ChromaDB.

- Input: list of chunks with metadata.
- Side effect: writes to the vector store at `VECTOR_STORE`.
- Uses: the configured embedding model.

### ingest_documents(paths: list[str]) -> int

Runs the full ingestion pipeline.

- Input: list of file paths.
- Output: count of chunks stored.

Example:

```python
from app.ingest import ingest_documents

count = ingest_documents(["data/documents/policy.pdf"])
print(f"stored {count} chunks")
```

## 3. app/retrieve.py

### build_index() -> HybridRetriever

Builds the BM25 index over stored chunks and opens the vector store.

- Output: a retriever object holding both indexes.
- Call once at app startup.

### retrieve(query: str, k: int = 4) -> list[RetrievalResult]

Runs hybrid retrieval.

- Input: question text, number of results.
- Output: ranked list of retrieval results.
- Combines: BM25 keyword results and vector results with RAG Fusion.

Example:

```python
from app.retrieve import build_index, retrieve

retriever = build_index()
results = retrieve("What is the refund policy?", k=4)
for r in results:
    print(r.chunk.source, r.chunk.page, r.score)
```

### rerank(query: str, results: list[RetrievalResult], top_k: int = 4) -> list[RetrievalResult]

Optionally reranks results with Cohere Rerank.

- Input: question, fused results, target count.
- Output: reordered results.
- Behavior: returns the input list unchanged when `CO_API_KEY` is missing.

## 4. app/generate.py

### generate_answer(question: str, chunks: list[Chunk]) -> Answer

Generates a cited answer from the retrieved chunks.

- Input: question and retrieved chunks.
- Output: an Answer model with answer text and citations.
- Prompt rule: answer only from the chunks, cite `[source, page]` per claim, state when the chunks lack the answer.

Example:

```python
from app.generate import generate_answer

answer = generate_answer("What is the refund policy?", [c.chunk for c in results])
print(answer.answer)
print(answer.citations)
```

## 5. app/chain.py

### ask(question: str) -> Answer

Runs the full pipeline for one question.

- Input: question text.
- Output: Answer with citations and retrieved chunks.
- Steps: retrieve, rerank, generate.

Example:

```python
from app.chain import ask

result = ask("What is the refund policy?")
print(result.answer)
for c in result.citations:
    print(f"{c.source} page {c.page}")
```

### reset_index() -> None

Clears the in-memory retriever so a new ingestion takes effect. Call after `ingest_documents`.

## 6. frontend/streamlit_app.py

No functions are called directly. Streamlit callbacks call `ingest_documents` for uploads and `ask` for chat. See `USER_GUIDE.md`.

## 7. scripts/evaluate.py

### run_evaluation(dataset_path: str) -> dict

Runs RAGAS metrics over an eval dataset.

- Input: path to a JSON or CSV dataset with columns `question`, `answer`, `ground_truth`, `contexts`.
- Output: dict of metric names to scores: `faithfulness`, `answer_relevancy`, `context_precision`.
- Side effect: writes a timestamped result file to `data/eval/`.

Example:

```python
from scripts.evaluate import run_evaluation

scores = run_evaluation("data/eval/questions.json")
print(scores)
```

## 8. Optional FastAPI Wrapper

For an interview demo, a thin FastAPI layer wraps the same functions. It adds no new logic.

| Endpoint | Method | Body | Response |
|---|---|---|---|
| /ask | POST | {"question": "..."} | Answer JSON |
| /ingest | POST | multipart file | {"chunks_stored": n} |
| /health | GET | none | {"status": "ok"} |

Example wrapper shape:

```python
from fastapi import FastAPI, UploadFile
from app.chain import ask

app = FastAPI()

@app.post("/ask")
def ask_question(body: dict):
    return ask(body["question"]).model_dump()

@app.post("/ingest")
async def ingest_file(file: UploadFile):
    path = f"data/documents/{file.filename}"
    with open(path, "wb") as f:
        f.write(await file.read())
    return {"chunks_stored": ingest_documents([path])}
```

This wrapper is optional and not part of the core milestones. Build it only if Harsh wants an API-style demo.
