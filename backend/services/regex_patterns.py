import re

# ==========================================================
# Enterprise Regex Patterns
# ==========================================================

PATTERNS = {

    # Pakistan CNIC
    "CNIC": re.compile(
        r"\b\d{5}-\d{7}-\d\b"
    ),

    # Email
    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        re.IGNORECASE
    ),

    # Pakistan Phone
    "PHONE": re.compile(
        r"\b(?:\+92|0)?3\d{2}[- ]?\d{7}\b"
    ),

    # OTP
    "OTP": re.compile(
        r"\b\d{4,8}\b"
    ),

    # Credit / Debit Card
    "CREDIT_CARD": re.compile(
        r"\b(?:\d[ -]?){13,19}\b"
    ),

    # IBAN
    "IBAN": re.compile(
        r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b"
    ),

    # URLs
    "URL": re.compile(
        r"(?:https?://|www\.)[^\s]+",
        re.IGNORECASE
    ),

    # Password
    "PASSWORD": re.compile(
        r"(?i)(?:password|pass|pwd)\s*[:=]?\s*\S+"
    ),

    # IPv4
    "IP_ADDRESS": re.compile(
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
    ),

    # API Key / Token
    "API_KEY": re.compile(
        r"(?i)(?:api[_-]?key|token)\s*[:=]?\s*[A-Za-z0-9_\-]{8,}"
    ),
}


def detect_patterns(text: str) -> dict:
    """
    Detect sensitive patterns in text.
    """

    if not text:
        return {}

    detected = {}

    for name, pattern in PATTERNS.items():

        matches = pattern.findall(text)

        if not matches:
            continue

        # Remove duplicates while preserving order
        unique = list(dict.fromkeys(matches))

        detected[name] = unique

    return detected