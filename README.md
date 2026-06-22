# Datasheet Extraction Tool

Extracts equipment nameplate / datasheet attributes from PDF documents
(scanned or digital) into per-equipment-type CSV files, using OCR +
a local AI model (Ollama) acting as an oil & gas equipment engineer.

## 1. Folder layout

Place everything inside:

```
C:\DevOps\DATASHEET EXTRACTION LATEST\
├── config.py
├── equipment_schema.py
├── attribute_synonyms.py
├── ocr_engine.py
├── ollama_client.py
├── equipment_detector.py
├── attribute_extractor.py
├── main.py
├── requirements.txt
├── Output Schema Based on Nameplate.xlsx
├── input_pdfs\          <- put your datasheet PDFs here
└── output\               <- CSV results are written here (one per equipment type)
```

## 2. One-time setup

### a) Python packages
```
pip install -r requirements.txt
```

### b) Tesseract OCR (Windows)
Download and install from:
https://github.com/UB-Mannheim/tesseract/wiki

If `tesseract.exe` is not automatically on your PATH, open `config.py`
and set:
```python
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### c) Ollama (local AI)
1. Install Ollama: https://ollama.com
2. Pull your model, e.g.:
   ```
   ollama pull qwen3.6
   ```
3. Make sure `ollama serve` is running (it usually runs automatically as
   a background service after install).
4. In `config.py`, set `OLLAMA_MODEL` to the EXACT name shown by:
   ```
   ollama list
   ```

   **Important - vision support:** to let the AI literally "look at"
   scanned pages/tables (the `OLLAMA_VISION_MODEL` fallback), the model
   must support image input (e.g. a "...vl" / vision variant such as
   `qwen2.5vl:7b`). If your model is text-only, set
   `OLLAMA_VISION_MODEL` to a vision model you have pulled, or the
   vision pass will simply return no results and the attribute stays
   blank.

## 3. Running

1. Drop one or more PDF datasheets into `input_pdfs\`.
2. Run:
   ```
   python main.py
   ```
3. Results are appended to `output\<EquipmentType>.csv`, e.g.
   `output\Rotating_Pump.csv`, one row per PDF. Equipment type is
   auto-detected per PDF, so a mixed folder of pumps, vessels,
   transformers, etc. is fine - each gets routed to its own CSV.

## 4. How it works

1. **OCR (`ocr_engine.py`)** - Each PDF page is read with PyMuPDF
   (native text). If a page has little/no text (i.e. it's a scanned
   image), Tesseract OCR is run on a rendered image of that page.
   Every page is also kept as an image for the AI vision fallback.

2. **Equipment detection (`equipment_detector.py`)** - The combined
   text is matched against keywords for each equipment type (sheet) in
   the Excel schema. If no clear match is found, the local AI model is
   asked to pick the best matching equipment category.

3. **Attribute extraction (`attribute_extractor.py`)**:
   - **Regex pass** - quick "Label: Value" matching using all known
     synonyms for each attribute (from `attribute_synonyms.py`).
   - **AI text pass** - anything not found by regex is sent (with the
     attribute list + synonyms) to the local AI model in a single
     request, instructing it to read tables carefully and return JSON.
   - **AI vision pass** - anything still missing is retried by sending
     the rendered page image(s) to the (vision) model, useful for
     scanned tables/nameplates that OCR garbled.

## 5. Customising attributes / synonyms

- **To add/remove attributes for an equipment type**: edit the
  corresponding sheet in `Output Schema Based on Nameplate.xlsx`
  (column "Attribute"). No code changes needed -
  `equipment_schema.py` reads the workbook fresh every run.

- **To add synonyms/aliases** (alternative labels a manufacturer might
  use for the same attribute): edit `attribute_synonyms.py`.
  - `GENERIC_SYNONYMS` - applies to common attributes across all
    equipment types (Manufacturer, Tag Number, Serial Number, etc.)
  - `SPECIFIC_SYNONYMS` - per equipment type (Excel sheet name), for
    attributes whose meaning/labelling is specific to that equipment.

  This file is fully independent from the extraction code, so you can
  freely edit it without breaking anything.

- **To add keywords used for equipment-type detection**: edit
  `EXTRA_KEYWORDS` in `equipment_detector.py`.

## 6. Tuning

In `config.py` you can adjust:
- `TEXT_LENGTH_THRESHOLD` - how little native text triggers OCR
- `PDF_RENDER_DPI` - image quality for OCR / AI vision (higher = slower
  but more accurate for small text)
- `AI_TEXT_CHAR_LIMIT` - how much text is sent to the AI per request
- `ENGINEER_SYSTEM_PROMPT` - the AI's "persona" / domain instructions

## 7. Notes on the sample datasheet

The sample PDF (`SKA_BNCPP-B_Datasheet_P-1340A.pdf`) is a Sulzer
"Certificate of Official Test" for pump P-1340A. It contains a mostly
text-based header section plus a large performance test table. The tool
will:
- detect it as `Rotating_Pump` (via "Pump Type", "Pump No.", etc.)
- pick up `Tag Number` (P-1340 A), `Manufacturer` (Sulzer), `Pump Type`
  (MSD 3x6x9EN / 9s), `Rated Flow` (102.5 m3/h), `Rated Head` (88.00 m /
  680.0 m... check units in source), `Rated Power`, `Rated Speed`
  (2976 rpm), `Efficiency` (72.6%), etc., from the header block via
  regex/AI, and can cross-check against the performance test table via
  the AI text/vision passes.
