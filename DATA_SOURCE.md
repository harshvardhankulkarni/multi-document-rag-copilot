# Data Source — P2 Multi-Document RAG Copilot

**Status:** REAL DATA FOUND. Large public domain corpus.

## The corpus (real, verified)

**Files:** `data/corpus/` — 16 public domain books from Project Gutenberg.

Run `python scripts/download_corpus.py` to fetch or refresh the full set into
`data/corpus/`. Current books (all public domain):

| File | Author | Size |
|---|---|---|
| gutenberg-pride-and-prejudice.txt | Jane Austen | 738 KB |
| gutenberg-alice-wonderland.txt | Lewis Carroll | 174 KB |
| gutenberg-dorian-gray.txt | Oscar Wilde | 466 KB |
| gutenberg-sherlock-adventures.txt | Arthur Conan Doyle | 608 KB |
| gutenberg-moby-dick.txt | Herman Melville | 1.23 MB |
| gutenberg-frankenstein.txt | Mary Shelley | 422 KB |
| gutenberg-tale-of-two-cities.txt | Charles Dickens | 772 KB |
| gutenberg-heart-of-darkness.txt | Joseph Conrad | 498 KB |
| gutenberg-dr-jekyll-and-mr-hyde.txt | R. L. Stevenson | 141 KB |
| gutenberg-wuthering-heights.txt | Emily Brontë | 662 KB |
| gutenberg-great-expectations.txt | Charles Dickens | 1.04 MB |
| gutenberg-tess-of-durberville.txt | Thomas Hardy | 20 KB |
| gutenberg-grimms-fairy-tales.txt | The Brothers Grimm | 560 KB |
| gutenberg-meditations.txt | Marcus Aurelius | 304 KB |
| gutenberg-the-prince.txt | Niccolò Machiavelli | 284 KB |
| gutenberg-dracula.txt | Bram Stoker | 871 KB |

Total: **16 books, ~8.3 MB** of clean UTF-8 text. That is a large, varied
corpus for a RAG copilot.

### Why it fits P2
P2 is a multi-document RAG copilot. It ingests documents, chunks and embeds
them, and answers questions with citations. Public domain books are the safest
real-world corpus you can use:

- Real text, real structure, no fake data.
- No copyright or licensing risk.
- Free to commit to a public repo.
- Hundreds of chunks across 16 works, so retrieval, reranking, and citations
  have real content to work on.
- Questions like "what is Mr Darcy like?" or "what does the Prince say about
  fear?" produce real retrievable answers.

### How to use it in the project

1. Put the TXT files in `data/corpus/` (the downloader does this).
2. The ingestor (`ingest.py`) loads them with a plain text loader.
3. Chunk with 800 chars and 100 overlap (config in `.env`).
4. Embed and store to ChromaDB.
5. Chat answers cite the source book and passage.

### Add more documents (optional)
Add any public manual, government report, or academic PDF. The ingestor
accepts PDF, DOCX, TXT, and Markdown.

## Synthetic fallback
Not needed. Real public-domain documents exist and are better. If you want a
specific topic set for demo questions, download targeted Project Gutenberg
IDs with `download_corpus.py`.

## Provenance
Project Gutenberg books are public domain in the US. The repo can include
them or link them. For a light repo, keep a subset and reference the source
URLs in the README.

## Redownload
```
python scripts/download_corpus.py
```