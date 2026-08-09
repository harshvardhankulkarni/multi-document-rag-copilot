"""scripts/evaluate_ragas.py

Run RAGAS evaluation over the eval set.

What this measures, in plain words:
- Faithfulness: does the answer stay inside the retrieved chunks?
  Judge-LLM checks each claim in the answer against the context.
- ResponseRelevancy: does the answer actually address the question?

The judge LLM is the SAME provider chain as generation (OpenRouter ->
Gemini -> OpenAI), because RAGAS metrics are LLM-judged. Embeddings
stay local (all-MiniLM-L6-v2).

Run from repo root:
    env -u PYTHONPATH venv/Scripts/python scripts/evaluate_ragas.py

Writes results to data/eval/ragas_results.json + .csv (gitignored).
"""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
from ragas import EvaluationDataset, evaluate
from ragas.dataset_schema import SingleTurnSample
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import AnswerRelevancy, Faithfulness
from langchain_openai import ChatOpenAI

from app.chain import answer_question

load_dotenv()

EVAL_SET = ROOT / "scripts" / "eval_set.json"
OUT_DIR = ROOT / "data" / "eval"


def _judge_llm() -> LangchainLLMWrapper:
    """Judge LLM. OpenAI-compatible, same style as generation.

    Builds a ChatOpenAI client. Prefers Gemini free (the verified-
    working provider today); falls back to OpenRouter if the Gemini
    key is missing. The model comes from GEMINI_MODEL in .env.
    """
    # Prefer Gemini: it is the verified-working free provider.
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    base_url = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    if not api_key:
        api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        model = os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-20b:free")

    chat = ChatOpenAI(
        api_key=api_key,
        base_url=base_url,
        model=model,
        temperature=0.1,
        max_tokens=1024,
    )
    return LangchainLLMWrapper(chat)


def _build_samples(rows: list[dict]) -> list[SingleTurnSample]:
    """Run the chain per question and pack the results as RAGAS samples."""
    samples = []
    for row in rows:
        q = row["user_input"]
        result = answer_question(q)
        hits = result["citations"]
        contexts = [h["excerpt"] for h in hits]
        samples.append(
            SingleTurnSample(
                user_input=q,
                response=result["answer"],
                retrieved_contexts=contexts,
                reference=row.get("reference"),
            )
        )
    return samples


def main() -> None:
    out_dir = OUT_DIR
    rows = json.loads(EVAL_SET.read_text(encoding="utf-8"))["questions"]
    print(f"[eval] {len(rows)} questions loaded from {EVAL_SET.name}")

    samples, exhausted = [], 0
    for row in rows:
        q = row["user_input"]
        result = answer_question(q)
        hits = result["citations"]
        contexts = [h["excerpt"] for h in hits]
        resp = result["answer"]
        if "Fix one key in .env" in resp:
            # all providers failed for this question; RAGAS cannot score
            # an error string, so skip the sample and count it.
            exhausted += 1
            print(f"[eval] SKIP (provider quota): {q}")
            continue
        samples.append(
            SingleTurnSample(
                user_input=q,
                response=resp,
                retrieved_contexts=contexts,
                reference=row.get("reference"),
            )
        )

    if not samples:
        print(
            f"[eval] no answerable questions ({exhausted} blocked by exhausted "
            "provider quotas). Add credits or wait for the daily reset, rerun."
        )
        summary = {
            "status": "blocked_by_quota",
            "num_questions": len(rows),
            "blocked": exhausted,
        }
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "ragas_summary.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )
        print(f"[eval] summary saved -> {out_dir / 'ragas_summary.json'}")
        return

    print(f"[eval] {len(samples)} scored, {exhausted} skipped (provider quota)")
    dataset = EvaluationDataset(samples=samples)

    metrics = [Faithfulness(), AnswerRelevancy()]
    llm = _judge_llm()

    print("[eval] running RAGAS faithfulness + relevancy (judge via Gemini)...")
    result = evaluate(dataset=dataset, metrics=metrics, llm=llm)

    out_dir.mkdir(parents=True, exist_ok=True)

    df = result.to_pandas()
    print("\n=== per-question scores ===")
    print(df.to_string(index=False))
    df.to_csv(out_dir / "ragas_results.csv", index=False)
    print(f"\n[eval] saved -> {out_dir / 'ragas_results.csv'}")
    print(f"[eval] columns: {list(df.columns)}")

    if {"faithfulness", "answer_relevancy"}.issubset(df.columns):
        agg = df["faithfulness"].mean()
        rel = df["answer_relevancy"].mean()
        print(f"\nMeans -> faithfulness: {agg:.3f}, answer_relevancy: {rel:.3f}")
        summary = {
            "num_questions": len(df),
            "faithfulness_mean": float(agg),
            "answer_relevancy_mean": float(rel),
        }
        (out_dir / "ragas_summary.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )
        print(f"[eval] summary saved -> {out_dir / 'ragas_summary.json'}")
    else:
        print("\n[eval] metric columns missing; check provider quota and rerun.")


if __name__ == "__main__":
    main()