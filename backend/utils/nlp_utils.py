import requests
from ..config import HUGGINGFACE_API_KEY

# -------------------------------
# Hugging Face Models
# -------------------------------

HF_API_URL_CLASSIFIER = (
    "https://api-inference.huggingface.co/models/ealvaradob/bert-finetuned-phishing"
)

HF_API_URL_NER = (
    "https://api-inference.huggingface.co/models/Davlan/xlm-roberta-base-ner-hrl"
)

# -------------------------------
# Authentication
# -------------------------------

headers = {
    "Authorization": f"Bearer {HUGGINGFACE_API_KEY}"
}

# -------------------------------
# Generic HuggingFace Request
# -------------------------------

def hf_request(payload: dict, model_url: str):

    try:

        response = requests.post(
            model_url,
            headers=headers,
            json=payload,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as e:

        return {
            "error": str(e)
        }


# -------------------------------
# Text Classification
# -------------------------------

def classify_text(text: str):
    """
    Enterprise phishing classification.

    Always returns a list.

    Example:

    [
        {
            "label":"Phishing",
            "score":0.98
        }
    ]
    """

    result = hf_request(
        {
            "inputs": text
        },
        HF_API_URL_CLASSIFIER
    )

    # API Error
    if isinstance(result, dict):

        if "error" in result:

            return [
                {
                    "label": "Unknown",
                    "score": 0,
                    "error": result["error"]
                }
            ]

    # Unexpected format
    if not isinstance(result, list):

        return [
            {
                "label": "Unknown",
                "score": 0
            }
        ]

    try:

        # HuggingFace usually returns [[...]]
        if isinstance(result[0], list):

            predictions = []

            for item in result[0]:

                predictions.append(

                    {
                        "label": item.get(
                            "label",
                            "Unknown"
                        ),

                        "score": round(
                            item.get(
                                "score",
                                0
                            ),
                            4
                        )
                    }

                )

            predictions.sort(
                key=lambda x: x["score"],
                reverse=True
            )

            return predictions

    except Exception:

        pass

    return [
        {
            "label": "Unknown",
            "score": 0
        }
    ]


# -------------------------------
# Named Entity Recognition
# -------------------------------

def extract_entities(text: str):

    result = hf_request(
        {
            "inputs": text
        },
        HF_API_URL_NER
    )

    if isinstance(result, dict):

        if "error" in result:

            return []

    if not isinstance(result, list):

        return []

    important_entities = {

        "ORG",

        "PERSON",

        "LOC",

        "CARDINAL",

        "MISC",

        "DATE"

    }

    filtered = []

    for ent in result:

        if ent.get("entity_group") not in important_entities:
            continue

        filtered.append(

            {
                "entity_group": ent.get(
                    "entity_group",
                    "Unknown"
                ),

                "word": ent.get(
                    "word",
                    ""
                ),

                "score": round(
                    ent.get(
                        "score",
                        0
                    ),
                    4
                ),

                "start": ent.get(
                    "start",
                    -1
                ),

                "end": ent.get(
                    "end",
                    -1
                )

            }

        )

    # Remove duplicates

    unique = []

    seen = set()

    for item in filtered:

        key = (

            item["entity_group"],

            item["word"]

        )

        if key not in seen:

            unique.append(item)

            seen.add(key)

    return unique