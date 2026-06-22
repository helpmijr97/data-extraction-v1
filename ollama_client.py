"""
OLLAMA AI CLIENT
================

Thin wrapper around the local Ollama REST API (http://localhost:11434).

Every prompt is prefixed with ENGINEER_SYSTEM_PROMPT (config.py) so the
model consistently behaves like an experienced oil & gas equipment
engineer who understands nameplate/datasheet terminology, units and
synonyms.

Two entry points:
    query_text(prompt)            -> text-only reasoning over OCR'd text
    query_vision(prompt, image)   -> send a rendered page image alongside
                                      the prompt, for models that support
                                      image input (vision models). Useful
                                      when a page is a scanned image/table
                                      that OCR garbled.
"""

import base64
import io
import json

import requests

from config import (
    OLLAMA_HOST,
    OLLAMA_MODEL,
    OLLAMA_VISION_MODEL,
    OLLAMA_TIMEOUT,
    ENGINEER_SYSTEM_PROMPT,
)


def _image_to_b64(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _call_ollama(model, prompt, image=None, temperature=0.0):
    payload = {
        "model": model,
        "system": ENGINEER_SYSTEM_PROMPT,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature},
    }
    if image is not None:
        payload["images"] = [_image_to_b64(image)]

    try:
        resp = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json=payload,
            timeout=OLLAMA_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        return (data.get("response") or "").strip()
    except requests.exceptions.ConnectionError:
        print("  [Ollama Error] Could not connect to Ollama. "
              "Is `ollama serve` running on this machine?")
        return ""
    except Exception as e:
        print(f"  [Ollama Error] {e}")
        return ""


def query_text(prompt, model=None, temperature=0.0):
    """Text-only query (no image)."""
    return _call_ollama(model or OLLAMA_MODEL, prompt, image=None, temperature=temperature)


def query_vision(prompt, image, model=None, temperature=0.0):
    """Query including a rendered page image (for vision-capable models)."""
    return _call_ollama(model or OLLAMA_VISION_MODEL, prompt, image=image, temperature=temperature)


def parse_json_response(raw):
    """
    Robustly parse a JSON object out of the model's raw text response,
    tolerating markdown code fences or extra commentary around the JSON.
    """
    if not raw:
        return {}

    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json\n", "", 1).replace("json\r\n", "", 1)

    try:
        return json.loads(cleaned)
    except Exception:
        pass

    # fall back to grabbing the first { ... } block
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(cleaned[start:end + 1])
        except Exception:
            pass

    return {}
