import os
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Local utils
from .utils import (
    nlp_utils,
    ocr_utils,
    stt_utils,
    redact_utils,
    translate_utils,
    url_utils,
)

# Risk Engine
from .services.risk_engine import calculate_risk

# -------------------------------
# FastAPI app setup
# -------------------------------
app = FastAPI(
    title="Multi-Language Fraud Detection API",
    description="Enterprise Multi-Language Phishing & Fraud Detection API",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# Models
# -------------------------------
class TextRequest(BaseModel):
    text: str


# -------------------------------
# Root endpoint
# -------------------------------
@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Enterprise Fraud Detection API Running"
    }


# -------------------------------
# Shared Analysis Pipeline
# -------------------------------
def analyze_pipeline(text: str):

    # 1️⃣ Language Detection
    lang = translate_utils.detect_language(text)

    translated = text

    if lang != "en" and lang != "unknown":
        translated = translate_utils.translate_text(
            text,
            target_lang="en"
        )

    # 2️⃣ AI Classification
    classification = nlp_utils.classify_text(translated)

    # 3️⃣ Named Entity Recognition
    entities = nlp_utils.extract_entities(translated)

    # 4️⃣ Enterprise Risk Engine
    risk = calculate_risk(translated)

    # 5️⃣ Redaction
    redacted = translated

    if isinstance(entities, list) and entities:
        redacted = redact_utils.redact_entities(
            redacted,
            entities
        )

    redacted = redact_utils.simple_regex_redact(redacted)

    # 6️⃣ URL Reputation
    urls = url_utils.extract_urls(translated)

    url_reputations = []

    for u in urls:

        normalized = url_utils.normalize_url(u)

        phishtank = url_utils.check_phishtank(normalized)
        
        url_reputations.append(
            {
                "url": u,
                "normalized": normalized,
                "phishtank": phishtank,
                "analysis": analysis
            }
        )

    # 7️⃣ Final Action
    action = risk["recommended_action"]

    # 8️⃣ Explanation
    explanation = (
        f"Risk Score: {risk['risk_score']}%. "
        f"Risk Level: {risk['risk_level']}. "
        f"Keywords: {', '.join(risk['keywords']) if risk['keywords'] else 'None'}. "
        f"Patterns: {', '.join(risk['patterns'].keys()) if risk['patterns'] else 'None'}."
    )

    # 9️⃣ Final Response
    return {

        "language": lang,

        "input_text": text,

        "translated_text": translated,

        "classification": classification,

        "risk_score": risk["risk_score"],

        "risk_level": risk["risk_level"],

        "recommended_action": risk["recommended_action"],

        "detected_keywords": risk["keywords"],

        "detected_patterns": risk["patterns"],

        "detected_entities": entities,

        "redacted_text": redacted,

        "urls": url_reputations,

        "action": action,

        "explanation": explanation,
    }


# -------------------------------
# Text Analysis
# -------------------------------
@app.post("/analyze_text")
def analyze_text(req: TextRequest):
    return analyze_pipeline(req.text)


# -------------------------------
# Image Analysis
# -------------------------------
@app.post("/analyze_image")
async def analyze_image(file: UploadFile = File(...)):

    suffix = os.path.splitext(file.filename)[1] or ".png"

    try:

        tmp_fd, tmp_path = tempfile.mkstemp(suffix=suffix)

        with os.fdopen(tmp_fd, "wb") as f:
            f.write(await file.read())

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to save uploaded file: {e}"
        )

    try:

        text = ocr_utils.extract_text_from_image(tmp_path)

        result = analyze_pipeline(text)

    except Exception as e:

        os.remove(tmp_path)

        raise HTTPException(
            status_code=500,
            detail=f"OCR Error: {e}"
        )

    os.remove(tmp_path)

    return result


# -------------------------------
# Audio Analysis
# -------------------------------
@app.post("/analyze_audio")
async def analyze_audio(file: UploadFile = File(...)):

    try:

        suffix = os.path.splitext(file.filename)[1] or ".ogg"

        tmp_fd, tmp_path = tempfile.mkstemp(suffix=suffix)

        with os.fdopen(tmp_fd, "wb") as f:
            f.write(await file.read())

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=f"Failed to save uploaded audio: {e}"
        )

    try:

        transcript = stt_utils.speech_to_text(
            tmp_path,
            language="ur-PK"
        )

    except Exception as e:

        os.remove(tmp_path)

        raise HTTPException(
            status_code=500,
            detail=f"Speech-to-Text Error: {e}"
        )

    os.remove(tmp_path)

    result = analyze_pipeline(transcript)

    return result