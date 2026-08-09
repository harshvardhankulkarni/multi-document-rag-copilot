"""app/ingest.py

Load every book in data/corpus/, chunk the text, embed each chunk,
and store the chunks in the local Chroma vector store.

Usage (from the project root, inside the venv):
    env -u PYTHONPATH venv/Scripts/python app/ingest.py
"""

import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

# ---- 1. Config -------------------------------------------------------------
load_dotenv()

CORPUS_DIR = Path("data/corpus")
VECTOR_STORE = Path(os.getenv("VECTOR_STORE", "data/vectorstore"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

COLLECTION_NAME = "corpus"


def main() -> None:
    # ---- 2. Read the books ---------------------------------------------------
    book_files = sorted(CORPUS_DIR.glob("*.txt"))
    if not book_files:
        raise SystemExit(
            f"No .txt files in {CORPUS_DIR}. "
            "Run scripts/download_corpus.py first."
        )
    print(f"Found {len(book_files)} books")

    # ---- 3. Load the embedding model -----------------------------------------
    print(f"Loading embedding model: {EMBEDDING_MODEL} ...")
    embedder = SentenceTransformer(EMBEDDING_MODEL)

    # ---- 4. Chunker: 800 chars, 100 overlap -----------------------------
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    # ---- 5. Open the vector store -------------------------------------------
    client = chromadb.PersistentClient(path=str(VECTOR_STORE))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "hnsw:space": "cosine",
            "embedding_model": EMBEDDING_MODEL,
            "chunk_size": str(CHUNK_SIZE),
            "chunk_overlap": str(CHUNK_OVERLAP),
        },
    )

    total_chunks = 0
    for book in book_files:
        text = book.read_text(encoding="utf-8", errors="replace")

        # ---- 6. Chunk --------------------------------------------------
        chunks = splitter.split_text(text)
        if not chunks:
            continue

        # ---- 7. Embed in one batch --------------------------------------
        vectors = embedder.encode(chunks, batch_size=32, show_progress_bar=False)

        ids = [
            f"{book.stem}-{i:05d}"
            for i in range(len(chunks))
        ]
        metadatas = [
            {"source": book.name}
            for _ in chunks
        ]

        # ---- 8. Store ----------------------------------------------------
        collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=vectors.tolist(),
            metadatas=metadatas,
        )
        total_chunks += len(chunks)
        print(f"  {book.name}: {len(chunks)} chunks")

    print(f"Stored {total_chunks} chunks in {COLLECTION_NAME} "
          f"({VECTOR_STORE})")


if __name__ == "__main__":
    main()