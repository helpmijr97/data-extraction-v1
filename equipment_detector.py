"""
EQUIPMENT TYPE DETECTION
========================

Given the extracted text of a PDF, determine which equipment-type sheet
in the Excel schema it corresponds to (e.g. "Rotating_Pump").

Two-stage approach:
  1. Keyword pass - look for the equipment name (and a few hand-picked
     keywords) from each sheet name directly in the document text. This
     is fast and works well for clearly-titled datasheets / certificates.
  2. AI pass (fallback) - if the keyword pass is inconclusive (no match,
     or a tie), ask the local Ollama model to pick the best matching
     equipment category from the list of options.
"""

import re

from ollama_client import query_text


# Extra keywords per sheet, in addition to the equipment name itself
# (derived automatically from the part of the sheet name after "_").
# Add more here if you find a document type that isn't being detected.
EXTRA_KEYWORDS = {
    "Rotating_Pump": ["pump", "centrifugal pump", "impeller", "npsh", "casing"],
    "Rotating_Compressor": ["compressor", "compression"],
    "Rotating_Fan": ["fan", "blower"],
    "Rotating_Generator": ["generator", "genset", "alternator"],
    "Rotating_Mixer": ["mixer", "agitator"],
    "Rotating_Motor": ["motor", "electric motor"],
    "Static_Vessel": ["vessel", "pressure vessel", "separator", "drum"],
    "Static_Tank": ["tank", "storage tank"],
    "Static_Heat Exchanger": ["heat exchanger", "shell & tube", "shell and tube", "cooler"],
    "Static_Dryer": ["dryer", "drying"],
    "Static_Filter Coalescer": ["filter", "coalescer", "filter coalescer"],
    "Electrical_Transformer": ["transformer"],
    "Electrical_UPS": ["ups", "uninterruptible power supply"],
    "Electrical_Relay": ["relay"],
    "Electrical_Switchboard": ["switchboard", "switchgear"],
    "Instrumentation_PSV": ["psv", "pressure safety valve", "relief valve"],
    "Instrumentation_Blowdown Valve": ["blowdown valve", "bdv"],
    "Instrumentation_Control Valve": ["control valve"],
    "Instrumentation_MOV": ["mov", "motor operated valve"],
    "Instrumentation_RO ": ["restriction orifice", "orifice plate"],
    "Instrumentation_Shutdown Valve": ["shutdown valve", "sdv"],
    "Instrumentation_Solenoid Valve": ["solenoid valve", "sov"],
    "Instrumentation_Sensor": ["sensor"],
    "Instrumentation_Transmitter": ["transmitter"],
    "Instrumentation_Detector": ["detector", "gas detector", "fire detector"],
    "Instrumentation_Flame Arrestor": ["flame arrestor", "flame arrester"],
    "Static_Damper": ["damper"],
    "Static_Pig Launcher": ["pig launcher", "pig receiver", "pig trap"],
    "Static_Crane": ["crane", "lifting"],
}


def _keyword_candidates(sheet_name):
    candidates = set(EXTRA_KEYWORDS.get(sheet_name, []))
    if "_" in sheet_name:
        equip_name = sheet_name.split("_", 1)[1].strip()
        if equip_name:
            candidates.add(equip_name.lower())
    return [c for c in candidates if c]


def detect_equipment_type_keywords(full_text, schema):
    """
    Returns (sheet_name, score) for the best keyword match, or (None, 0)
    if nothing matched at all.
    """
    text_lower = full_text.lower()
    best_sheet = None
    best_score = 0

    for sheet_name in schema:
        score = 0
        for kw in _keyword_candidates(sheet_name):
            score += len(re.findall(re.escape(kw), text_lower))
        if score > best_score:
            best_score = score
            best_sheet = sheet_name

    return best_sheet, best_score


def detect_equipment_type_ai(full_text, schema):
    """
    AI fallback: ask the model to choose from the list of equipment-type
    sheet names based on the document content.
    """
    options = list(schema.keys())
    options_str = "\n".join(f"- {o}" for o in options)

    prompt = f"""Based on the following oil & gas equipment document text,
identify which equipment category this datasheet / certificate belongs to.

Choose EXACTLY ONE option from this list and respond with ONLY that exact
option text, with no extra words, punctuation, or explanation:

{options_str}

Document text (excerpt):
---
{full_text[:3000]}
---
"""
    raw = query_text(prompt).strip()

    # exact match first
    for o in options:
        if raw.strip().lower() == o.strip().lower():
            return o

    # then substring match either direction
    for o in options:
        if o.strip().lower() in raw.lower() or raw.lower() in o.strip().lower():
            return o

    return None


def detect_equipment_type(full_text, schema):
    """
    Main entry point. Returns the best-matching sheet name, or None.
    """
    sheet, score = detect_equipment_type_keywords(full_text, schema)
    if sheet and score >= 1:
        return sheet

    # No clear keyword match -> ask the AI
    return detect_equipment_type_ai(full_text, schema)
