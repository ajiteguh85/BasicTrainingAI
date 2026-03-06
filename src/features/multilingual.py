"""
Multi-Language Support — Auto-detect and respond in customer's language.

Supported languages (via Llama 3.3 70B built-in capability):
  - Indonesian (Bahasa Indonesia)
  - English
  - Arabic
  - Malay
  - And more (the model handles most languages natively)

The bot automatically detects the customer's language and instructs
the LLM to respond in the same language.

Upsell value: +Rp 300,000
"""

from langchain_core.messages import SystemMessage


# ── Language detection patterns ────────────────────────────────────────────
LANGUAGE_PATTERNS = {
    "id": {  # Indonesian
        "keywords": [
            "apa", "berapa", "dimana", "kapan", "kenapa", "siapa", "bagaimana",
            "harga", "stok", "beli", "pesan", "kirim", "ada", "tidak", "saya",
            "mau", "tolong", "terima kasih", "permisi", "selamat",
        ],
        "name": "Indonesian (Bahasa Indonesia)",
        "greeting": "Halo! Saya siap membantu Anda. 😊",
    },
    "ar": {  # Arabic
        "keywords": ["مرحبا", "كيف", "ماذا", "أين", "متى", "لماذا", "من", "سعر", "متوفر"],
        "name": "Arabic",
        "greeting": "مرحباً! أنا هنا لمساعدتك. 😊",
    },
    "ms": {  # Malay
        "keywords": ["apa", "berapa", "mana", "bila", "kenapa", "siapa", "macam mana",
                     "harga", "stok", "beli", "hantar", "ada", "tak", "saya", "nak"],
        "name": "Malay (Bahasa Melayu)",
        "greeting": "Halo! Saya sedia membantu anda. 😊",
    },
    "en": {  # English (default)
        "keywords": ["what", "how", "where", "when", "why", "who", "price", "stock",
                     "buy", "order", "ship", "hello", "hi", "thanks", "please"],
        "name": "English",
        "greeting": "Hello! I'm ready to help you. 😊",
    },
}


class LanguageDetector:
    """
    Detect user language and adapt bot responses accordingly.

    Usage:
        detector = LanguageDetector()
        lang = detector.detect("Berapa harga hoodie?")
        # Returns: "id"
    """

    def detect(self, text: str, default: str = "en") -> str:
        """
        Detect the language of a text message.

        Args:
            text: The user's message.
            default: Default language code if detection fails.

        Returns:
            Language code (e.g., "id", "en", "ar").
        """
        text_lower = text.lower()

        # Count keyword matches per language
        scores = {}
        for lang_code, lang_data in LANGUAGE_PATTERNS.items():
            score = sum(1 for kw in lang_data["keywords"] if kw in text_lower)
            if score > 0:
                scores[lang_code] = score

        if not scores:
            return default

        # Return language with highest score
        return max(scores, key=scores.get)

    def get_language_instruction(self, lang_code: str) -> str:
        """
        Get a system prompt instruction for responding in the detected language.

        Args:
            lang_code: ISO language code.

        Returns:
            Instruction string to append to system prompt.
        """
        lang_name = LANGUAGE_PATTERNS.get(lang_code, {}).get("name", "English")
        return (
            f"IMPORTANT: The customer is writing in {lang_name}. "
            f"You MUST respond in {lang_name} only. "
            "Match their language exactly."
        )

    def get_greeting(self, lang_code: str) -> str:
        """Get a greeting in the detected language."""
        return LANGUAGE_PATTERNS.get(lang_code, LANGUAGE_PATTERNS["en"])["greeting"]

    def enhance_system_message(self, base_prompt: str, detected_lang: str) -> str:
        """
        Enhance a system prompt with language instructions.

        Args:
            base_prompt: The base system prompt.
            detected_lang: Detected language code.

        Returns:
            Enhanced prompt with language instruction.
        """
        lang_instruction = self.get_language_instruction(detected_lang)
        return f"{base_prompt}\n\n{lang_instruction}"
