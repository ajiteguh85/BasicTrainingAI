"""Utility helper functions."""

from typing import Optional


def format_price(amount: int, currency: str = "Rp") -> str:
    """Format an integer price as a readable currency string."""
    return f"{currency} {amount:,}"


def truncate_text(text: str, max_length: int = 200, suffix: str = "...") -> str:
    """Truncate text to max_length characters."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def detect_language_simple(text: str) -> str:
    """
    Quick language detection using keyword patterns.
    Returns 'id' for Indonesian, 'en' for English, 'ar' for Arabic.
    """
    id_keywords = ["apa", "berapa", "dimana", "harga", "stok", "ada", "mau", "saya", "tidak"]
    ar_keywords = ["مرحبا", "كيف", "ماذا", "سعر"]

    text_lower = text.lower()
    id_score = sum(1 for kw in id_keywords if kw in text_lower)
    ar_score = sum(1 for kw in ar_keywords if kw in text)

    if ar_score > 0:
        return "ar"
    if id_score >= 2:
        return "id"
    return "en"


def sanitize_input(text: str, max_length: int = 1000) -> str:
    """Sanitize user input — remove excess whitespace and truncate."""
    text = " ".join(text.split())  # Normalize whitespace
    return text[:max_length]


def is_question(text: str) -> bool:
    """Heuristic check if text is a question."""
    question_words = ["what", "how", "where", "when", "why", "who", "is", "are", "can",
                      "apa", "bagaimana", "dimana", "kapan", "kenapa", "siapa", "apakah"]
    text_lower = text.lower().strip()
    return text_lower.endswith("?") or any(text_lower.startswith(w) for w in question_words)
