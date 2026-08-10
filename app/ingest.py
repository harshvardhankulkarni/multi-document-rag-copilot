"""app/ingest.py

Load every book in data/corpus/, chunk the text, embed each chunk,
and store the chunks in the local Chroma vector store.

Supports: .txt, .pdf, .docx, .pptx

Usage (from the project root, inside the venv):
    env -u PYTHONPATH venv/Scripts/python app/ingest.py
"""

import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

# Optional imports for extra formats
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None

try:
    from pptx import Presentation
except ImportError:
    Presentation = None


# ---- 1. Config -------------------------------------------------------------
load_dotenv()

CORPUS_DIR = Path("data/corpus")
VECTOR_STORE = Path(os.getenv("VECTOR_STORE", "data/vectorstore"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

COLLECTION_NAME = "corpus"

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx", ".pptx"}


def extract_text(file_path: Path) -> str:
    """Extract text from supported file formats."""
    ext = file_path.suffix.lower()

    if ext == ".txt":
        return file_path.read_text(encoding="utf-8", errors="replace")

    if ext == ".pdf":
        if PdfReader is None:
            raise RuntimeError("pypdf not installed. Run: pip install pypdf")
        reader = PdfReader(str(file_path))
        text_parts = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return "\n".join(text_parts)

    if ext == ".docx":
        if DocxDocument is None:
            raise RuntimeError("python-docx not installed. Run: pip install python-docx")
        doc = DocxDocument(str(file_path))
        return "\n".join(p.text for p in doc.paragraphs if p.text)

    if ext == ".pptx":
        if Presentation is None:
            raise RuntimeError("python-pptx not installed. Run: pip install python-pptx")
        prs = Presentation(str(file_path))
        text_parts = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        if para.text:
                            text_parts.append(para.text)
        return "\n".join(text_parts)

    raise ValueError(f"Unsupported file extension: {ext}")


def main() -> None:
    # ---- 2. Find all supported files ----------------------------------------
    book_files = []
    for ext in SUPPORTED_EXTENSIONS:
        book_files.extend(CORPUS_DIR.glob(f"*{ext}"))
    book_files = sorted(book_files)

    if not book_files:
        raise SystemExit(
            f"No supported files in {CORPUS_DIR}. "
            f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}. "
            "Run scripts/download_corpus.py first."
        )
    print(f"Found {len(book_files)} files")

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
        try:
            text = extract_text(book)
        except Exception as e:
            print(f"  {book.name}: SKIPPED - {e}")
            continue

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