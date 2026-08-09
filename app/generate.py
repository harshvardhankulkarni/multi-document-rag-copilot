"""app/generate.py

Grounded generation with citations. Calls the first working LLM
provider among a failover chain: OpenRouter, then Gemini (Google AI
Studio), then OpenAI. When one provider hits its daily limit or errors,
the next provider in the chain takes over. If every provider fails, the
real error from each provider is returned.

Usage:
    from app.generate import generate_answer, last_provider
    answer = generate_answer("What color is the whale?", hits)
    print(last_provider)  # which provider answered
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

SYSTEM_PROMPT = (
    "You are a precise Q&A assistant. "
    "Use ONLY the context below to answer. "
    "If the answer is not in the context, say: "
    '"I could not find this in the sources." '
    "Cite every fact with [source_name] from the chunk metadata."
)

# Provider chain, tried in order. All speak the OpenAI-compatible API,
# so one client builder serves them all.
PROVIDERS = [
    {
        "name": "openrouter",
        "api_key_env": "OPENROUTER_API_KEY",
        "base_url_env": "OPENROUTER_BASE_URL",
        "base_url_default": "https://openrouter.ai/api/v1",
        "model_env": "OPENROUTER_MODEL",
        "model_default": "openai/gpt-oss-20b:free",
    },
    {
        "name": "gemini",
        "api_key_env": "GEMINI_API_KEY",
        "base_url_env": "GEMINI_BASE_URL",
        "base_url_default": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model_env": "GEMINI_MODEL",
        "model_default": "gemini-2.5-flash",
    },
    {
        "name": "openai",
        "api_key_env": "OPENAI_API_KEY",
        "base_url_env": "OPENAI_BASE_URL",
        "base_url_default": "https://api.openai.com/v1",
        "model_env": "OPENAI_MODEL",
        "model_default": "gpt-4o-mini",
    },
]

last_provider = None  # updated on every successful generation


def _client_for(provider: dict) -> OpenAI | None:
    """Build a client for one provider, or None if the key is missing."""
    api_key = os.getenv(provider["api_key_env"], "").strip()
    if not api_key:
        return None
    base_url = os.getenv(provider["base_url_env"], provider["base_url_default"])
    return OpenAI(api_key=api_key, base_url=base_url)


def _model_for(provider: dict) -> str:
    return os.getenv(provider["model_env"], provider["model_default"])


def build_context(hits: list[dict]) -> str:
    """Format retrieved hits into a numbered context block."""
    lines = []
    for i, hit in enumerate(hits, start=1):
        source = hit.get("source", "unknown")
        text = hit["text"].strip()
        lines.append(f"[{source}] {text}")
    return "\n\n".join(lines)


def _try_provider(provider: dict, prompt: str) -> tuple[str | None, str]:
    """One attempt on one provider.

    Returns (answer_text, error_detail). On success error_detail is
    empty. On failure answer_text is None and error_detail explains why.
    """
    global last_provider
    if not os.getenv(provider["api_key_env"], "").strip():
        return None, "no API key set in .env"
    client = _client_for(provider)
    model = _model_for(provider)
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=400,
        )
        content = resp.choices[0].message.content
        if content and content.strip():
            last_provider = provider["name"]
            return content.strip(), ""
        return None, "empty response from model"
    except Exception as e:
        # Any provider error (429 daily cap, 401/403 bad key, 5xx
        # outage) moves us to the next provider in the chain.
        return None, f"{type(e).__name__}: {e}"


def generate_answer(question: str, hits: list[dict]) -> str:
    """Walk the provider chain until one answers.

    Tries OpenRouter first, then Gemini, then OpenAI. If all three
    fail, returns the errors from every provider in order.
    """
    global last_provider
    if not hits:
        last_provider = "none"
        return "I could not find this in the sources."

    context = build_context(hits)
    prompt = f"CONTEXT:\n{context}\n\nQUESTION: {question}"

    errors = []
    for provider in PROVIDERS:
        answer, error = _try_provider(provider, prompt)
        if answer is not None:
            print(f"[generate] answered via {provider['name']}")
            return answer
        errors.append(f"{provider['name']}: {error}")
        print(f"[generate] {provider['name']} failed")

    detail = " | ".join(errors)
    return (
        "All providers failed. Details:\n" + detail +
        "\n\nFix one key in .env (or add credits) to resume generation."
    )


def main() -> None:
    from app.retrieve import HybridRetriever

    retriever = HybridRetriever()
    questions = [
        "Which character kept a diary of the whale?",
        "What does the number 42 refer to in the book?",
        "Describe the countess and her fortune.",
        "What is the secret between Jekyll and Hyde?",
    ]

    for q in questions:
        print(f"\n=== Q: {q}")
        hits = retriever.hybrid_search(q)
        ans = generate_answer(q, hits)
        print(f"A: {ans}")
        print(f"(provider: {last_provider})")


if __name__ == "__main__":
    main()