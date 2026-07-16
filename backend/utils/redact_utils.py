import re

# ==========================================================
# Generic Mask Function
# ==========================================================

def mask_middle(text: str, keep_left=2, keep_right=2, mask_char="*"):

    if not text:
        return text

    if len(text) <= keep_left + keep_right:
        return mask_char * len(text)

    return (
        text[:keep_left]
        + mask_char * (len(text) - keep_left - keep_right)
        + text[-keep_right:]
    )


# ==========================================================
# Entity Redaction (NER)
# ==========================================================

def redact_entities(text: str, entities: list):

    if not entities:
        return text

    redacted = text

    entities = sorted(
        entities,
        key=lambda x: x.get("start", 0),
        reverse=True
    )

    for ent in entities:

        start = ent.get("start", 0)
        end = ent.get("end", start)

        if start >= 0 and end > start:

            redacted = (
                redacted[:start]
                + "[REDACTED]"
                + redacted[end:]
            )

    return redacted


# ==========================================================
# Regex Redaction
# ==========================================================

def simple_regex_redact(text: str):

    # -----------------------------------
    # Pakistan CNIC
    # -----------------------------------

    text = re.sub(
        r"\b\d{5}-\d{7}-\d\b",
        "[REDACTED_CNIC]",
        text
    )

    # -----------------------------------
    # Email
    # -----------------------------------

    text = re.sub(

        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

        "[REDACTED_EMAIL]",

        text

    )

    # -----------------------------------
    # Pakistan Phone
    # -----------------------------------

    text = re.sub(

        r"\b(?:\+92|0)?3\d{2}[- ]?\d{7}\b",

        "[REDACTED_PHONE]",

        text

    )

    # -----------------------------------
    # Credit Card
    # -----------------------------------

    text = re.sub(

        r"\b(?:\d[ -]*?){13,19}\b",

        "[REDACTED_CARD]",

        text

    )

    # -----------------------------------
    # OTP
    # -----------------------------------

    text = re.sub(

        r"\b\d{4,8}\b",

        "[REDACTED_OTP]",

        text

    )

    # -----------------------------------
    # Password
    # -----------------------------------

    text = re.sub(

        r"(?i)(password\s*[:=]?\s*)(\S+)",

        r"\1[REDACTED]",

        text

    )

    # -----------------------------------
    # IBAN
    # -----------------------------------

    text = re.sub(

        r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b",

        "[REDACTED_IBAN]",

        text

    )

    # -----------------------------------
    # URLs
    # -----------------------------------

    text = re.sub(

        r"https?://[^\s]+",

        "[REDACTED_URL]",

        text

    )

    # -----------------------------------
    # IPv4
    # -----------------------------------

    text = re.sub(

        r"\b(?:\d{1,3}\.){3}\d{1,3}\b",

        "[REDACTED_IP]",

        text

    )

    # -----------------------------------
    # API Keys / Tokens
    # -----------------------------------

    text = re.sub(

        r"(?i)(api[_-]?key|token)\s*[:=]?\s*[A-Za-z0-9_\-]{8,}",

        "[REDACTED_API_KEY]",

        text

    )

    return text