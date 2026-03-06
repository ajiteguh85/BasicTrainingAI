"""
LLM Configuration — Groq API with best free models.

Best FREE models on Groq (as of 2025):
  - llama-3.3-70b-versatile  : Most capable, recommended for production
  - llama-3.1-8b-instant     : Fastest, best for high-volume
  - mixtral-8x7b-32768       : Longest context window (32k tokens)
  - gemma2-9b-it             : Google Gemma, fast & efficient
"""

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


# ── Available free Groq models ─────────────────────────────────────────────
FREE_MODELS = {
    "llama-3.3-70b": "llama-3.3-70b-versatile",       # Best overall
    "llama-3.1-8b": "llama-3.1-8b-instant",            # Fastest
    "mixtral-8x7b": "mixtral-8x7b-32768",              # Longest context
    "gemma2-9b": "gemma2-9b-it",                       # Google Gemma
}

DEFAULT_MODEL = "llama-3.3-70b-versatile"


def get_llm(
    model: str = None,
    temperature: float = 0.7,
    max_tokens: int = 1024,
    streaming: bool = False,
) -> ChatGroq:
    """
    Get a configured Groq LLM instance.

    Args:
        model: Groq model name. Defaults to env GROQ_MODEL or llama-3.3-70b-versatile.
        temperature: Creativity level (0.0 = deterministic, 1.0 = creative).
        max_tokens: Maximum response tokens.
        streaming: Enable streaming responses.

    Returns:
        ChatGroq: Configured LLM instance ready for use.

    Example:
        >>> llm = get_llm()
        >>> response = llm.invoke("Hello, how are you?")
        >>> print(response.content)
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found!\n"
            "1. Go to https://console.groq.com\n"
            "2. Create a free account\n"
            "3. Generate an API key\n"
            "4. Add to .env: GROQ_API_KEY=gsk_your_key"
        )

    selected_model = model or os.getenv("GROQ_MODEL", DEFAULT_MODEL)

    return ChatGroq(
        api_key=api_key,
        model=selected_model,
        temperature=temperature,
        max_tokens=max_tokens,
        streaming=streaming,
    )


def get_fast_llm() -> ChatGroq:
    """Get the fastest Groq model for low-latency responses."""
    return get_llm(model="llama-3.1-8b-instant", temperature=0.5)


def get_smart_llm() -> ChatGroq:
    """Get the most capable free Groq model for complex reasoning."""
    return get_llm(model="llama-3.3-70b-versatile", temperature=0.7)
