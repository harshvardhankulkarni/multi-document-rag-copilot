"""app/chain.py

End-to-end pipeline: retrieve + grounded generation.
Single entry point for the UI and the tests.

Usage:
    from app.chain import answer_question
    ans = answer_question("What does Ahab want?")
"""

from app.retrieve import HybridRetriever
from app.generate import generate_answer

_retriever = None


def _get_retriever() -> HybridRetriever:
    global _retriever
    if _retriever is None:
        _retriever = HybridRetriever()
    return _retriever


def answer_question(question: str, k: int = 4) -> dict:
    """Retrieve top-k chunks, then generate a cited answer.

    Returns:
        {
            "question": str,
            "answer": str,
            "citations": list[dict],  # each has source, text excerpt
        }
    """
    retriever = _get_retriever()
    hits = retriever.hybrid_search(question, k=k)
    answer = generate_answer(question, hits)
    citations = [
        {"source": h.get("source", "unknown"), "excerpt": h["text"][:200].replace("\n", " ")}
        for h in hits
    ]
    return {"question": question, "answer": answer, "citations": citations}


def main() -> None:
    test_questions = [
        "What does Captain Ahab want from the white whale?",
        "Who is Tess Durbeyfield?",
        "What is the chemical formula mentioned in Jekyll and Hyde?",
    ]
    for q in test_questions:
        result = answer_question(q)
        print(f"\nQ: {result['question']}")
        print(f"A: {result['answer']}")
        print("Citations:")
        for c in result["citations"]:
            print(f"  [{c['source']}] {c['excerpt']}")


if __name__ == "__main__":
    main()