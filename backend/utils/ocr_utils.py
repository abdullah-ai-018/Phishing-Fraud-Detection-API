import os
import re
import easyocr

# ==========================================================
# Lazy Load EasyOCR (Render Friendly)
# ==========================================================

_reader = None


def get_reader():
    """
    Load EasyOCR only when required.
    Prevents Render startup timeout.
    """
    global _reader

    if _reader is None:
        print("[OCR] Loading EasyOCR model...")
        _reader = easyocr.Reader(
            ["en", "ur"],
            gpu=False
        )
        print("[OCR] EasyOCR Ready")

    return _reader


SUPPORTED_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".bmp",
    ".webp",
    ".tiff"
}


# ==========================================================
# Image Validation
# ==========================================================

def validate_image(image_path):

    if not os.path.exists(image_path):
        raise FileNotFoundError("Image not found.")

    ext = os.path.splitext(image_path)[1].lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported image format: {ext}"
        )


# ==========================================================
# OCR Extraction
# ==========================================================

def extract_text_from_image(image_path):

    validate_image(image_path)

    reader = get_reader()

    try:

        results = reader.readtext(
            image_path,
            detail=1
        )

        texts = []

        for item in results:

            confidence = item[2]

            if confidence >= 0.40:
                texts.append(item[1])

        return " ".join(texts)

    except Exception as e:

        raise RuntimeError(
            f"OCR Error: {e}"
        )


# ==========================================================
# Sensitive Entity Detection
# ==========================================================

def extract_sensitive_entities(text):

    entities = {}

    patterns = {

        "CNIC":
        r"\b\d{5}-\d{7}-\d\b",

        "EMAIL":
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

        "PHONE":
        r"\b(?:\+92|0)?3\d{2}[- ]?\d{7}\b",

        "OTP":
        r"\b\d{4,8}\b",

        "CARD":
        r"\b(?:\d[ -]*?){13,19}\b",

        "IBAN":
        r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b",

        "URL":
        r"https?://[^\s]+"

    }

    for key, pattern in patterns.items():

        matches = re.findall(pattern, text)

        if matches:
            entities[key] = matches

    return entities
