"""
MAIN BATCH PROCESSING SCRIPT
=============================

Run this to process every PDF in INPUT_PDF_DIR (config.py):

    python main.py

For each PDF:
  1. Extract text from every page (native text, OCR fallback via Tesseract).
  2. Detect the equipment type by matching keywords against the Excel
     schema sheet names (with an AI fallback for ambiguous cases).
  3. Extract every attribute defined for that equipment type, using:
       - a fast regex pre-pass,
       - an AI text pass (local Ollama model, "oil & gas engineer" persona),
       - an AI vision pass for scanned/image-based pages or tables.
  4. Append the results as a new row to
       output/<EquipmentType>.csv
     (one CSV file per equipment type / Excel sheet).

Add new PDFs to INPUT_PDF_DIR and re-run at any time; results are appended.
"""

import csv
import glob
import os

from config import INPUT_PDF_DIR, OUTPUT_DIR
from equipment_schema import load_schema
from ocr_engine import extract_pdf_pages
from equipment_detector import detect_equipment_type
from attribute_extractor import extract_attributes_for_pdf


def process_pdf(pdf_path, schema):
    fname = os.path.basename(pdf_path)
    print(f"\n[1/3] Reading & OCR'ing: {fname}")
    pages = extract_pdf_pages(pdf_path)

    n_ocr = sum(1 for p in pages if p["source"] == "ocr")
    print(f"      {len(pages)} page(s) total, {n_ocr} required OCR")

    full_text = "\n".join(p["text"] for p in pages)

    print("[2/3] Detecting equipment type...")
    equip_type = detect_equipment_type(full_text, schema)
    if not equip_type:
        print("      Could not determine equipment type - skipping.")
        return None, None

    print(f"      -> {equip_type}")

    attributes = schema[equip_type]
    print(f"[3/3] Extracting {len(attributes)} attribute(s)...")
    data = extract_attributes_for_pdf(equip_type, attributes, pages)
    data["Source File"] = fname

    found = sum(1 for a in attributes if data.get(a))
    print(f"      Extracted {found}/{len(attributes)} attribute(s)")

    return equip_type, data


def write_results(schema, results_by_equipment):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for equip_type, rows in results_by_equipment.items():
        attributes = schema[equip_type]
        fieldnames = ["Source File"] + attributes

        out_path = os.path.join(OUTPUT_DIR, f"{equip_type}.csv")
        write_header = not os.path.exists(out_path)

        with open(out_path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                writer.writeheader()
            for row in rows:
                writer.writerow(row)

        print(f"Wrote {len(rows)} record(s) -> {out_path}")


def main():
    schema = load_schema()
    print(f"Loaded schema for {len(schema)} equipment type(s).")

    pdf_files = sorted(glob.glob(os.path.join(INPUT_PDF_DIR, "*.pdf")))
    if not pdf_files:
        print(f"No PDF files found in: {INPUT_PDF_DIR}")
        return

    print(f"Found {len(pdf_files)} PDF file(s) to process.")

    results_by_equipment = {}

    for pdf_path in pdf_files:
        try:
            equip_type, data = process_pdf(pdf_path, schema)
        except Exception as e:
            print(f"  [ERROR] Failed to process {pdf_path}: {e}")
            continue

        if equip_type is None:
            continue

        results_by_equipment.setdefault(equip_type, []).append(data)

    if results_by_equipment:
        write_results(schema, results_by_equipment)
    else:
        print("No results to write.")


if __name__ == "__main__":
    main()
