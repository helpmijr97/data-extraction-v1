"""
ATTRIBUTE EXTRACTION
====================

For a given equipment type and its list of attributes (from the Excel
schema), extracts values from the OCR'd / parsed PDF pages.

Strategy per document:
  1. REGEX PRE-PASS
     Quick "Label: Value" style matching across all attribute synonyms
     (attribute_synonyms.py). Cheap and catches the obvious cases without
     needing the AI at all.

  2. AI TEXT PASS
     For everything the regex pass missed, send the full document text
     (plus the attribute list + synonyms) to the local Ollama model in a
     single request, asking it to read any tables it finds and return a
     JSON object of attribute -> value. The model is told to act as an
     oil & gas equipment engineer (see config.ENGINEER_SYSTEM_PROMPT).

  3. AI VISION PASS (fallback)
     For attributes still missing afterwards, and specifically for pages
     that were flagged as image-based / low-text (needs_vision=True),
     re-send the rendered page image to the model so it can visually read
     tables, stamps, or scanned nameplates that OCR could not capture
     cleanly.
"""

import re

from attribute_synonyms import get_synonyms
from ollama_client import query_text, query_vision, parse_json_response
from config import AI_TEXT_CHAR_LIMIT


# ---------------------------------------------------------------------------
# 1. REGEX PRE-PASS
# ---------------------------------------------------------------------------
# A "next label" lookahead: a short run of Capitalised word(s) followed by
# an optional bracketed unit and then a separator (: or ;). Used to stop
# capturing a value before the next "Label: Value" pair on the same line
# (common in densely packed OCR'd tables/headers).
_NEXT_LABEL_LOOKAHEAD = r'(?=\s+[A-Z][A-Za-z\.\'/\- ]{1,35}\s*[\[\(]?\s*[:;]|\s*$)'


def _regex_search(full_text, synonyms):
    """
    Looks for "Label : Value" / "Label[unit]: Value" / "Label; Value"
    patterns (anywhere in a line, not just at the start - many datasheets
    pack several label/value pairs per line) for any of the given synonym
    labels. Returns the first reasonable match, or None.
    """
    for line in full_text.splitlines():
        line_stripped = line.strip()
        if not line_stripped:
            continue
        for syn in synonyms:
            pattern = re.compile(
                r'(?:^|\s)' + re.escape(syn)
                + r'\s*(?:\[[^\]\n]*\]|\([^\)\n]*\))?\s*[:;]\s*'
                + r'(.+?)' + _NEXT_LABEL_LOOKAHEAD,
                re.IGNORECASE,
            )
            m = pattern.search(line_stripped)
            if m:
                val = m.group(1).strip().strip(",;").strip()
                if (
                    val
                    and 0 < len(val) <= 60
                    and val not in (":", "-", ".")
                    and len(val.split()) <= 3
                ):
                    return val
    return None


# ---------------------------------------------------------------------------
# 2 & 3. AI PASSES
# ---------------------------------------------------------------------------
def _build_prompt(equipment_type, attributes, synonyms_map, text):
    equip_label = equipment_type.split("_", 1)[-1].strip()

    attr_lines = []
    for attr in attributes:
        syns = [s for s in synonyms_map[attr] if s != attr]
        if syns:
            attr_lines.append(f'- "{attr}"  (may also appear as: {", ".join(syns)})')
        else:
            attr_lines.append(f'- "{attr}"')
    attr_block = "\n".join(attr_lines)

    return f"""You are reading a datasheet / nameplate / certificate of test
for a "{equip_label}" used in an oil & gas facility.

The document below may contain tables (sometimes split across multiple
columns, or with headers above the data). Carefully match each table
column header to the correct row value before extracting.

Extract the following attributes:
{attr_block}

Document text:
---
{text}
---

Respond with ONLY a single valid JSON object (no markdown, no code fences,
no commentary). The JSON keys must be EXACTLY the attribute names listed
above (verbatim, including punctuation). Each value must be the extracted
value as a plain string, including its unit if shown (e.g. "102.5 m3/h").
If an attribute genuinely cannot be found anywhere in the document, set its
value to null.
"""


def _ai_text_pass(equipment_type, attributes, synonyms_map, pages):
    full_text = "\n\n".join(
        f"--- Page {p['page_num']} ---\n{p['text']}" for p in pages
    )[:AI_TEXT_CHAR_LIMIT]

    prompt = _build_prompt(equipment_type, attributes, synonyms_map, full_text)
    raw = query_text(prompt)
    return parse_json_response(raw)


def _ai_vision_pass(equipment_type, attributes, synonyms_map, pages):
    """
    For each page that looks image-heavy / low text (or as a last resort,
    all pages), send the rendered page image to the vision model along
    with the still-missing attributes.
    """
    result = {}
    remaining = list(attributes)

    # Prioritise pages flagged as needing vision, then try the rest.
    ordered_pages = sorted(pages, key=lambda p: not p.get("needs_vision", False))

    for p in ordered_pages:
        if not remaining:
            break
        prompt = _build_prompt(
            equipment_type, remaining, synonyms_map, p["text"][:4000]
        )
        raw = query_vision(prompt, p["image"])
        parsed = parse_json_response(raw)
        for attr in list(remaining):
            val = parsed.get(attr)
            if val and str(val).strip().lower() not in ("null", "none", "n/a", "not_found", ""):
                result[attr] = str(val).strip()
                remaining.remove(attr)

    return result


# ---------------------------------------------------------------------------
# MAIN ENTRY POINT
# ---------------------------------------------------------------------------
def extract_attributes_for_pdf(equipment_type, attributes, pages):
    """
    Returns a dict: {attribute_name: extracted_value_or_empty_string}
    """
    synonyms_map = {a: get_synonyms(equipment_type, a) for a in attributes}
    full_text = "\n".join(p["text"] for p in pages)

    final = {}
    still_missing = []

    # --- 1. Regex pre-pass ---
    for attr in attributes:
        val = _regex_search(full_text, synonyms_map[attr])
        if val:
            final[attr] = val
        else:
            still_missing.append(attr)

    # --- 2. AI text pass ---
    if still_missing:
        ai_result = _ai_text_pass(equipment_type, still_missing, synonyms_map, pages)
        for attr in list(still_missing):
            val = ai_result.get(attr)
            if val and str(val).strip().lower() not in ("null", "none", "n/a", "not_found", ""):
                final[attr] = str(val).strip()
                still_missing.remove(attr)

    # --- 3. AI vision pass (for anything still missing) ---
    if still_missing:
        vision_result = _ai_vision_pass(equipment_type, still_missing, synonyms_map, pages)
        for attr in list(still_missing):
            if attr in vision_result:
                final[attr] = vision_result[attr]
                still_missing.remove(attr)

    # Fill anything still missing with an empty string
    for attr in still_missing:
        final[attr] = ""

    # Ensure the result is in the same order as the schema
    return {attr: final.get(attr, "") for attr in attributes}
