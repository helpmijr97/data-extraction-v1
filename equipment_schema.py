"""
Loads the equipment -> attribute schema from the Excel workbook.

Each sheet in the workbook represents one equipment type (the sheet name
encodes "<Domain>_<Equipment>", e.g. "Rotating_Pump", "Static_Tank").
Each sheet is expected to have a header row followed by rows of:
    No. | Attribute

This module does NOT need to be edited when attributes change in the
Excel file -- it will always reflect whatever is currently in the workbook.

To add/remove attributes for an equipment type, edit the Excel file
directly (add or remove rows in the relevant sheet).
"""

import openpyxl
from config import SCHEMA_EXCEL


def load_schema():
    """
    Returns a dict:
        {
          "Rotating_Pump": ["Manufacturer", "Tag Number", "Model", ...],
          "Static_Tank":  [...],
          ...
        }
    """
    wb = openpyxl.load_workbook(SCHEMA_EXCEL, data_only=True)
    schema = {}
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        attrs = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row and len(row) > 1 and row[1] is not None:
                attr = str(row[1]).strip()
                if attr:
                    attrs.append(attr)
        if attrs:
            # normalise sheet name (Excel sometimes has trailing spaces, e.g. "Instrumentation_RO ")
            schema[sheet_name.strip()] = attrs
    return schema


def get_equipment_list():
    """Returns a list of all equipment-type sheet names."""
    return list(load_schema().keys())


if __name__ == "__main__":
    # quick self-test / preview
    schema = load_schema()
    for equip, attrs in schema.items():
        print(f"{equip}  ({len(attrs)} attributes)")
        for a in attrs:
            print(f"    - {a}")
