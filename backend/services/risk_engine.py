from .fraud_rules import (
    HIGH_RISK_KEYWORDS,
    URGENCY_KEYWORDS,
    SCAM_KEYWORDS,
    PHISHING_KEYWORDS,
    SOCIAL_ENGINEERING,
)

from .regex_patterns import detect_patterns


PATTERN_SCORE = {
    "CNIC": 25,
    "EMAIL": 5,
    "PHONE": 10,
    "OTP": 30,
    "CREDIT_CARD": 40,
    "IBAN": 30,
    "PASSWORD": 35,
    "URL": 15,
    "IP_ADDRESS": 10,
    "API_KEY": 40,
}


def calculate_risk(text: str):
    """
    Calculate fraud risk score based on keywords and regex patterns.
    """

    if not text:
        return {
            "risk_score": 0,
            "risk_level": "LOW",
            "recommended_action": "ALLOW",
            "keywords": [],
            "patterns": {},
        }

    score = 0
    detected_keywords = []

    lower = text.lower()

    all_rules = {}

    all_rules.update(HIGH_RISK_KEYWORDS)
    all_rules.update(URGENCY_KEYWORDS)
    all_rules.update(SCAM_KEYWORDS)
    all_rules.update(PHISHING_KEYWORDS)
    all_rules.update(SOCIAL_ENGINEERING)

    # Keyword scoring
    for word, value in all_rules.items():

        if word.lower() in lower:

            score += value

            detected_keywords.append(word)

    # Regex scoring
    patterns = detect_patterns(text)

    for pattern_name in patterns:

        score += PATTERN_SCORE.get(pattern_name, 5)

    score = min(score, 100)

    # Risk Level
    if score >= 80:
        level = "CRITICAL"
        action = "BLOCK"

    elif score >= 60:
        level = "HIGH"
        action = "QUARANTINE"

    elif score >= 30:
        level = "MEDIUM"
        action = "REVIEW"

    else:
        level = "LOW"
        action = "ALLOW"

    return {
        "risk_score": score,
        "risk_level": level,
        "recommended_action": action,
        "keywords": detected_keywords,
        "patterns": patterns,
    }