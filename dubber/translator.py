from deep_translator import GoogleTranslator


def translate(text: str, target_lang: str) -> str:
    """Translate text to target language using Google Translate (free)."""
    if not text.strip():
        return text
    # deep-translator handles long text by splitting automatically
    translator = GoogleTranslator(source="auto", target=target_lang)
    return translator.translate(text)
