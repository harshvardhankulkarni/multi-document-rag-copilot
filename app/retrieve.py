"""app/retrieve.py

Hybrid retrieval over the Chroma corpus: vector search plus BM25,
fused by reciprocal rank fusion. Returns the top-k chunks with
source metadata for the generation step.

Usage:
    from app.retrieve import hybrid_search
    hits = hybrid_search("What color is the whale?")
"""

import os
import re
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

load_dotenv()

VECTOR_STORE = Path(os.getenv("VECTOR_STORE", "data/vectorstore"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
RETRIEVAL_K = 4

COLLECTION_NAME = "corpus"

RRF_K = 60  # RRF constant, standard value


def _tokenize(text: str) -> list[str]:
    """Split text into lowercase alphanumeric tokens."""
    return re.findall(r"[a-z0-9]+", text.lower())


class HybridRetriever:
    """One object holding the vector index, the BM25 index,
    and the fusion."""

    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(path=str(VECTOR_STORE))
        self.collection = self.client.get_collection(COLLECTION_NAME)
        self._embedder = None
        self._bm25 = None
        self._bm25_chunks: list[str] = []

    def _load_embedder(self) -> SentenceTransformer:
        if self._embedder is None:
            self._embedder = SentenceTransformer(EMBEDDING_MODEL)
        return self._embedder

    def _load_bm25(self) -> BM25Okapi:
        """Build the BM25 index from all stored chunks, once."""
        if self._bm25 is None:
            data = self.collection.get(include=["documents", "metadatas"])
            self._bm25_chunks = data["documents"]
            tokenized = [_tokenize(c) for c in self._bm25_chunks]
            self._bm25 = BM25Okapi(tokenized)
        return self._bm25

    def vector_search(self, query: str, k: int = 20) -> list[dict]:
        embedder = self._load_embedder()
        query_vec = embedder.encode([query]).tolist()
        hits = self.collection.query(
            query_embeddings=query_vec,
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )
        results = []
        for doc, meta, dist in zip(
            hits["documents"][0],
            hits["metadatas"][0],
            hits["distances"][0],
        ):
            results.append(
                {"text": doc, "source": meta["source"], "distance": dist}
            )
        return results

    def bm25_search(self, query: str, k: int = 20) -> list[dict]:
        bm25 = self._load_bm25()
        scores = bm25.get_scores(_tokenize(query))
        # rank by BM25 score, keep only chunks with at least one hit
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        results = []
        for i in order:
            if scores[i] <= 0:
                break
            results.append(
                {
                    "text": self._bm25_chunks[i],
                    "source": f"bm25",
                    "score": float(scores[i]),
                }
            )
            if len(results) >= k:
                break
        return results

    def hybrid_search(self, query: str, k: int = RETRIEVAL_K) -> list[dict]:
        """Run both searches, fuse by rank position."""
        vec_hits = self.vector_search(query)
        bm25_hits = self.bm25_search(query)

        # RRF: score each hit by 1/(RRF_K + rank), rank counting from 1.
        fused: dict[int, float] = {}
        for rank, hit in enumerate(vec_hits, start=1):
            fused[id(hit)] = fused.get(id(hit), 0) + 1 / (RRF_K + rank)
        for rank, hit in enumerate(bm25_hits, start=1):
            fused[id(hit)] = fused.get(id(hit), 0) + 1 / (RRF_K + rank)

        # Map back to chunks: one pass over both lists to keep text/source.
        lookup: dict[int, dict] = {}
        for hit in vec_hits:
            lookup[id(hit)] = hit
        for hit in bm25_hits:
            lookup[id(hit)] = hit

        top = sorted(fused, key=fused.get, reverse=True)[:k]
        return [lookup[chunk_id] for chunk_id in top]


def main() -> None:
    retriever = HybridRetriever()
    queries = [
        "Which character kept a diary of the whale?",
        "What does the number 42 refer to in the book?",
        "Describe the countess and her fortune.",
        "What is the secret between Jekyll and Hyde?",
    ]
    for q in queries:
        print(f"\n=== Q: {q}")
        for hit in retriever.hybrid_search(q):
            print(f"  [{hit.get('source')}] {hit['text'][:90]}".replace("\n", " "))
        if not retriever.hybrid_search(q):
            print("  (no hits)")


if __name__ == "__main__":
    main()