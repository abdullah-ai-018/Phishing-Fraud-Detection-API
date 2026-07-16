"""
Enterprise Fraud Rules
"""

# High Risk Keywords
HIGH_RISK_KEYWORDS = {
    "otp": 30,
    "one time password": 30,
    "verification code": 30,
    "cvv": 35,
    "atm pin": 35,
    "pin code": 35,
    "password": 30,
    "cnic": 25,
    "identity card": 25,
    "passport": 25,
    "bank account": 25,
    "credit card": 30,
    "debit card": 30,
    "swift": 20,
    "iban": 20,
}

# Urgency Words
URGENCY_KEYWORDS = {
    "urgent": 15,
    "immediately": 15,
    "now": 10,
    "today": 10,
    "limited": 10,
    "expire": 15,
    "expires": 15,
    "act now": 15,
}

# Scam Keywords
SCAM_KEYWORDS = {
    "lottery": 25,
    "winner": 20,
    "gift": 15,
    "free money": 25,
    "claim reward": 25,
    "bonus": 10,
    "investment": 15,
    "crypto": 15,
    "bitcoin": 15,
    "wallet": 15,
    "refund": 15,
    "tax refund": 20,
}

# Phishing Keywords
PHISHING_KEYWORDS = {
    "click here": 25,
    "login": 15,
    "verify account": 25,
    "account suspended": 30,
    "confirm identity": 25,
    "update account": 20,
    "security alert": 20,
    "reset password": 20,
}

# Social Engineering
SOCIAL_ENGINEERING = {
    "trust me": 10,
    "don't tell anyone": 20,
    "secret": 15,
    "confidential": 10,
    "family emergency": 20,
    "help me": 10,
}