import requests
from langdetect import detect, LangDetectException
from functools import lru_cache

# Public LibreTranslate API
LIBRE_TRANSLATE_URL = "https://libretranslate.de/translate"

# -------------------------------
# Language Detection
# -------------------------------

def detect_language(text: str) -> str:
    """
    Detect language safely.
    """

    if not text or len(text.strip()) < 3:
        return "unknown"

    try:
        return detect(text)

    except LangDetectException:
        return "unknown"

    except Exception:
        return "unknown"


# -------------------------------
# Translation
# -------------------------------

@lru_cache(maxsize=500)
def translate_text(
    text: str,
    target_lang: str = "en"
):
    """
    Translate text.

    Uses cache to avoid repeated API calls.
    """

    if not text:
        return text

    try:

        payload = {
            "q": text,
            "source": "auto",
            "target": target_lang,
            "format": "text"
        }

        response = requests.post(
            LIBRE_TRANSLATE_URL,
            data=payload,
            timeout=8
        )

        if response.status_code == 200:

            data = response.json()

            return data.get(
                "translatedText",
                text
            )

        return text

    except Exception:

        return text