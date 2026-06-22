"""
Central configuration for the Datasheet Extraction tool.
Edit the values below to match your local environment.
"""

import os

# ---------------------------------------------------------------------------
# FOLDERS
# ---------------------------------------------------------------------------
# Root project folder (everything else is relative to this)
BASE_DIR = r"C:\DevOps\DATASHEET EXTRACTION LATEST"

# Folder where you drop the PDF datasheets to be processed (batch mode)
INPUT_PDF_DIR = os.path.join(BASE_DIR, "input_pdfs")

# Folder where the output CSV files (one per equipment type) will be written
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# Path to the Excel schema file that defines, per sheet (equipment type),
# the list of attributes to extract.
SCHEMA_EXCEL = os.path.join(BASE_DIR, "Output Schema Based on Nameplate.xlsx")

# ---------------------------------------------------------------------------
# OCR (Tesseract)
# ---------------------------------------------------------------------------
# If tesseract.exe is not on your Windows PATH, set the full path here, e.g:
# r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# Leave as None if `tesseract` is already callable from the command line.
TESSERACT_CMD = None

# Language(s) for Tesseract OCR (e.g. "eng" or "eng+msa")
OCR_LANG = "eng"

# DPI used when rendering PDF pages to images (for OCR and AI vision)
PDF_RENDER_DPI = 250

# If a page's native (digital) text has fewer than this many characters,
# the page is treated as "image-based" and OCR is run on it.
TEXT_LENGTH_THRESHOLD = 40

# ---------------------------------------------------------------------------
# OLLAMA (local AI model)
# ---------------------------------------------------------------------------
# Default Ollama REST API endpoint
OLLAMA_HOST = "http://localhost:11434"

# Exact model name as shown by `ollama list`, e.g. "qwen3.6", "qwen2.5:14b",
# or a vision-capable model such as "qwen2.5vl:7b" if you need the model
# to literally "look" at scanned/embedded images.
OLLAMA_MODEL = "qwen3.6"

# Set to a vision-capable model name if different from OLLAMA_MODEL.
# Used only for the image-based fallback pass (reading scanned pages /
# tables as images). If you are not sure, leave it the same as OLLAMA_MODEL.
OLLAMA_VISION_MODEL = "qwen3.6"

# Timeout (seconds) for each Ollama request
OLLAMA_TIMEOUT = 300

# How many characters of page text to send to the AI per request
AI_TEXT_CHAR_LIMIT = 12000

# ---------------------------------------------------------------------------
# AI "PERSONA" — used as the system / leading instruction for every AI call
# ---------------------------------------------------------------------------
ENGINEER_SYSTEM_PROMPT = (
    "You are a senior oil & gas equipment engineer with decades of experience "
    "reading equipment nameplates, datasheets, certificates of test, and "
    "performance test records for rotating equipment (pumps, compressors, "
    "fans, generators, motors, mixers), static equipment (vessels, tanks, "
    "heat exchangers, dryers, filters/coalescers), electrical equipment "
    "(transformers, UPS, relays, switchboards) and instrumentation "
    "(valves, transmitters, sensors, detectors, etc.). "
    "You are fluent in the abbreviations, units and synonyms used across "
    "different manufacturers and regions (for example: 'Q' = Flow Rate, "
    "'H' = Head, 'kW' = Power, 'rpm' = Rotational Speed, 'Tag No.' = Tag "
    "Number, 'S/N' = Serial Number, 'Mfr' = Manufacturer). When reading "
    "tables, you correctly match column headers to the values in each row, "
    "even when the table layout is irregular or contains OCR noise."
)
