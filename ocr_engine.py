"""
OCR / TEXT EXTRACTION MODULE
============================

Handles getting text out of a PDF page using two layers:

  1. Native text extraction (PyMuPDF) - fast and accurate for digitally
     generated PDFs / text layers.
  2. Tesseract OCR fallback - used automatically when a page has little or
     no extractable native text (i.e. it is a scanned image / photo).

Each page is also rendered to a PIL image, which is passed along so the
AI (Ollama) module can visually inspect tables / diagrams / stamps that
plain OCR may garble.
"""

import io

import fitz  # PyMuPDF
import pytesseract
from PIL import Image

from config import (
    TESSERACT_CMD,
    OCR_LANG,
    PDF_RENDER_DPI,
    TEXT_LENGTH_THRESHOLD,
)

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def _render_page_to_image(page, dpi=PDF_RENDER_DPI):
    zoom = dpi / 72
    matrix = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=matrix)
    return Image.open(io.BytesIO(pix.tobytes("png")))


def _ocr_image(img, lang=OCR_LANG):
    try:
        return pytesseract.image_to_string(img, lang=lang)
    except Exception as e:
        print(f"  [OCR Error] {e}")
        return ""


def extract_pdf_pages(pdf_path):
    """
    Extracts text + a rendered image for every page of a PDF.

    Returns a list of dicts, one per page:
        {
            "page_num": 1,
            "text": "...",          # best-effort text (native or OCR)
            "source": "native"|"ocr",
            "image": <PIL.Image>,    # rendered page, used for AI vision fallback
            "needs_vision": bool,    # True if native+OCR text looks too sparse
        }
    """
    doc = fitz.open(pdf_path)
    pages = []

    for i, page in enumerate(doc):
        native_text = page.get_text("text") or ""
        img = _render_page_to_image(page)

        if len(native_text.strip()) >= TEXT_LENGTH_THRESHOLD:
            text = native_text
            source = "native"
        else:
            ocr_text = _ocr_image(img)
            if len(ocr_text.strip()) >= len(native_text.strip()):
                text = ocr_text
                source = "ocr"
            else:
                text = native_text
                source = "native"

        needs_vision = len(text.strip()) < TEXT_LENGTH_THRESHOLD

        pages.append({
            "page_num": i + 1,
            "text": text,
            "source": source,
            "image": img,
            "needs_vision": needs_vision,
        })

    doc.close()
    return pages


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        pages = extract_pdf_pages(sys.argv[1])
        for p in pages:
            print(f"--- Page {p['page_num']} ({p['source']}, "
                  f"needs_vision={p['needs_vision']}) ---")
            print(p["text"][:500])
            print()
