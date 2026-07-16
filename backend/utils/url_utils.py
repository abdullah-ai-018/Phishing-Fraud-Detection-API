import re
import ipaddress
import requests
from urllib.parse import urlparse, urlunparse

try:
    from ..config import PHISHTANK_API_KEY, ABUSEIPDB_API_KEY
except ImportError:
    PHISHTANK_API_KEY = None
    ABUSEIPDB_API_KEY = None


PHISHTANK_API = "https://checkurl.phishtank.com/checkurl/"
ABUSEIPDB_API = "https://api.abuseipdb.com/api/v2/check"


# -------------------------------
# URL Extraction
# -------------------------------

def extract_urls(text: str):
    """
    Extract URLs including www links.
    """
    pattern = re.compile(
        r"(https?://[^\s]+|www\.[^\s]+)",
        re.IGNORECASE
    )

    return pattern.findall(text)


# -------------------------------
# Normalize URL
# -------------------------------

def normalize_url(url: str):

    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    parsed = urlparse(url)

    cleaned = parsed._replace(
        query="",
        fragment=""
    )

    return urlunparse(cleaned)


# -------------------------------
# Detect IP URL
# -------------------------------

def is_ip_url(url: str):

    try:

        hostname = urlparse(url).hostname

        ipaddress.ip_address(hostname)

        return True

    except Exception:

        return False


# -------------------------------
# HTTPS Check
# -------------------------------

def is_https(url: str):

    return url.lower().startswith("https://")


# -------------------------------
# URL Shorteners
# -------------------------------

SHORTENERS = {

    "bit.ly",

    "tinyurl.com",

    "t.co",

    "goo.gl",

    "ow.ly",

    "is.gd",

    "buff.ly",

    "rebrand.ly",

    "cutt.ly"

}


def is_shortened(url: str):

    try:

        host = urlparse(normalize_url(url)).netloc.lower()

        return any(
            s in host
            for s in SHORTENERS
        )

    except Exception:

        return False


# -------------------------------
# PhishTank
# -------------------------------

def check_phishtank(url: str):

    if not PHISHTANK_API_KEY:

        return {
            "status": "Not Configured"
        }

    try:

        response = requests.post(

            PHISHTANK_API,

            data={
                "url": url,
                "format": "json",
                "app_key": PHISHTANK_API_KEY
            },

            timeout=8

        )

        if response.status_code == 200:

            return response.json()

    except Exception as e:

        return {
            "error": str(e)
        }

    return {
        "status": "Unknown"
    }


# -------------------------------
# AbuseIPDB
# -------------------------------

def check_abuseip(ip):

    if not ABUSEIPDB_API_KEY:

        return {
            "status": "Not Configured"
        }

    try:

        response = requests.get(

            ABUSEIPDB_API,

            headers={
                "Key": ABUSEIPDB_API_KEY,
                "Accept": "application/json"
            },

            params={
                "ipAddress": ip,
                "maxAgeInDays": 90
            },

            timeout=8

        )

        if response.status_code == 200:

            return response.json()

    except Exception as e:

        return {
            "error": str(e)
        }

    return {
        "status": "Unknown"
    }


# -------------------------------
# URL Risk Analyzer
# -------------------------------

def analyze_url(url):

    score = 0

    reasons = []

    if not is_https(url):

        score += 20

        reasons.append("HTTP (Not HTTPS)")

    if is_shortened(url):

        score += 25

        reasons.append("Shortened URL")

    if is_ip_url(url):

        score += 30

        reasons.append("IP Address URL")

    return {

        "url": url,

        "risk_score": min(score, 100),

        "reasons": reasons

    }