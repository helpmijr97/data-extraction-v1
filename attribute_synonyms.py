"""
ATTRIBUTE SYNONYMS / ALIASES
============================

This file is intentionally SEPARATE from the extraction logic so you can
freely add, remove or tweak synonyms without touching anything else.

Datasheets from different manufacturers label the same attribute in many
different ways (e.g. "Rated Flow" might appear as "Design Flow", "Q",
"Capacity", "Quantity[m3/h]", etc.). The lists below tell both the
regex pre-pass AND the AI extraction prompt which alternative labels to
look for.

There are two levels:

1. GENERIC_SYNONYMS
   Applies to ANY equipment type, for attribute names that are common
   across most sheets (Manufacturer, Tag Number, Model, Serial Number,
   Year of Manufacture, etc.)

2. SPECIFIC_SYNONYMS
   Per equipment-type (matching the sheet name from the Excel schema,
   e.g. "Rotating_Pump"), for attributes whose meaning is specific to
   that equipment (e.g. "NPSHr", "Impeller Material" for pumps).

HOW TO ADD / EDIT:
  - To add a synonym for an attribute that applies everywhere, add it to
    GENERIC_SYNONYMS under the EXACT attribute name as written in the
    Excel schema.
  - To add a synonym that only makes sense for one equipment type, add it
    under SPECIFIC_SYNONYMS[<sheet name>][<attribute name>].
  - Attribute names (the dict keys) MUST exactly match the "Attribute"
    column text in the Excel schema sheet for that equipment.
  - You do not need to list the attribute name itself - it is always
    included automatically.
"""

# ---------------------------------------------------------------------------
# 1. GENERIC SYNONYMS - apply across all / most equipment sheets
# ---------------------------------------------------------------------------
GENERIC_SYNONYMS = {
    "Manufacturer": [
        "Manufacturer", "Mfr", "Mfg", "Make", "Maker", "Manufactured By",
        "Vendor", "Supplier", "Built By", "Company", "OEM",
    ],
    "Model": [
        "Model", "Model No", "Model No.", "Model Number", "Type",
        "Type Designation", "Model / Type", "Model/Type",
    ],
    "Serial Number": [
        "Serial Number", "Serial No", "Serial No.", "S/N", "SN",
        "Ser. No", "Ser No", "Manufacturer Serial No", "Mfr Serial No",
    ],
    "Year of Manufacture": [
        "Year of Manufacture", "Year Manufactured", "Manufacturing Year",
        "Year Built", "Mfg Year", "Date of Manufacture", "Year Made",
        "Build Year", "YOM",
    ],
    "Year Manufactured": [
        "Year Manufactured", "Year of Manufacture", "Manufacturing Year",
        "Year Built", "Mfg Year", "Date of Manufacture", "Year Made",
        "Build Year", "YOM",
    ],
    "Tag Number": [
        "Tag Number", "Tag No", "Tag No.", "Equipment Tag", "Item No",
        "Item Number", "Asset No", "Asset Number", "Tag",
    ],
    "Applicable Standard": [
        "Applicable Standard", "Standard", "Code", "Design Code",
        "Applicable Code", "Codes & Standards", "Manufacturing Standard",
    ],
    "Design Pressure": [
        "Design Pressure", "MAWP", "Maximum Allowable Working Pressure",
        "Rated Pressure", "Pressure Rating",
    ],
    "Maximum Working Pressure": [
        "Maximum Working Pressure", "Max Working Pressure", "MAWP",
        "Maximum Allowable Working Pressure", "Working Pressure",
    ],
    "Operating Temperature": [
        "Operating Temperature", "Design Temperature", "Working Temperature",
        "Temperature Rating", "Temp Range", "Operating Temp",
    ],
    "Design Temperature": [
        "Design Temperature", "Operating Temperature", "Maximum Temperature",
        "Temperature Rating", "Temp Range",
    ],
    "Rated Power": [
        "Rated Power", "Power", "Power Rating", "Output Power",
        "kW Rating", "Nameplate Power", "Shaft Power",
    ],
    "Rated Speed": [
        "Rated Speed", "Speed", "RPM", "Rotational Speed", "Design Speed",
        "Operating Speed",
    ],
    "Efficiency": [
        "Efficiency", "Eff", "Eff'y", "Rated Efficiency", "Nameplate Efficiency",
    ],
}


# ---------------------------------------------------------------------------
# 2. SPECIFIC SYNONYMS - per equipment type (Excel sheet name)
# ---------------------------------------------------------------------------
SPECIFIC_SYNONYMS = {

    "Rotating_Pump": {
        "Tag Number": [
            "Tag Number", "Tag No", "Tag No.", "Pump Tag", "Equipment Tag",
            "Pump No.", "Pump Number",
        ],
        "Pump Type": [
            "Pump Type", "Type", "Pump Model Type", "Type of Pump",
        ],
        "Rated Flow": [
            "Rated Flow", "Design Flow", "Flow Rate", "Capacity", "Quantity",
            "Q", "Duty Flow", "Rated Capacity", "Flow",
        ],
        "Rated Head": [
            "Rated Head", "Design Head", "Head", "H", "Total Head",
            "Discharge Head", "Differential Head",
        ],
        "Rated Speed": [
            "Rated Speed", "Speed", "RPM", "Rotational Speed", "Design Speed",
            "Driver Speed",
        ],
        "Rated Power": [
            "Rated Power", "Power", "Shaft Power", "Driver Rating",
            "BHP", "Brake Horsepower", "Absorbed Power", "Driver Power",
        ],
        "Design Pressure": [
            "Design Pressure", "Casing Design Pressure",
            "Maximum Allowable Casing Pressure",
        ],
        "Maximum Working Pressure": [
            "Maximum Working Pressure", "Max Working Pressure",
            "Maximum Allowable Working Pressure", "MAWP",
        ],
        "Operating Temperature": [
            "Operating Temperature", "Pumping Temperature", "Liquid Temperature",
            "Temperature", "Design Temperature",
        ],
        "Impeller Diameter": [
            "Impeller Diameter", "Impeller Dia", "Impeller Test Dia",
            "Impeller Dia D2", "Impeller Cut Dia",
        ],
        "NPSHr": [
            "NPSHr", "NPSH Required", "Required NPSH", "NPSH(r)", "NPSH3",
        ],
        "Suction Connection Size": [
            "Suction Connection Size", "Suction Branch Dia", "Suction Nozzle Size",
            "Suction Size", "Suction Flange Size", "Suction Branch",
        ],
        "Discharge Connection Size": [
            "Discharge Connection Size", "Discharge Branch Dia",
            "Discharge Nozzle Size", "Discharge Size", "Discharge Flange Size",
            "Discharge Branch",
        ],
        "Seal Type": [
            "Seal Type", "Shaft Seal", "Mechanical Seal Type", "Seal",
        ],
        "Casing Material": [
            "Casing Material", "Casing Matl", "Body Material", "Casing Matl.",
        ],
        "Impeller Material": [
            "Impeller Material", "Impeller Matl", "Impeller Matl.",
        ],
        "Rotation Direction": [
            "Rotation Direction", "Direction of Rotation", "Rotation",
        ],
        "Efficiency": [
            "Efficiency", "Pump Efficiency", "Eff", "Eff'y", "Efficiency[%]",
            "Rated Efficiency",
        ],
        "Model": [
            "Model", "Pump Model", "Model No.",
        ],
        "Serial Number": [
            "Serial Number", "Serial No", "S/N", "Pump Serial No",
        ],
    },

    "Rotating_Compressor": {
        "Compressor Tag Number": [
            "Compressor Tag Number", "Tag Number", "Tag No", "Tag No.",
            "Compressor Tag", "Equipment Tag",
        ],
        "Rated Flow": [
            "Rated Flow", "Capacity", "Flow Rate", "Design Flow", "ACFM",
            "MMSCFD", "Inlet Flow",
        ],
        "Rated Speed": [
            "Rated Speed", "Speed", "RPM", "Rotational Speed",
        ],
        "Rated Power": [
            "Rated Power", "Power", "Shaft Power", "BHP", "Driver Power",
        ],
        "Discharge Pressure": [
            "Discharge Pressure", "Outlet Pressure", "Design Discharge Pressure",
        ],
        "Suction Pressure": [
            "Suction Pressure", "Inlet Pressure", "Design Suction Pressure",
        ],
        "Discharge Temperature": [
            "Discharge Temperature", "Outlet Temperature",
        ],
        "Suction Temperature": [
            "Suction Temperature", "Inlet Temperature",
        ],
    },

    "Rotating_Fan": {
        "Fan Tag Number": [
            "Fan Tag Number", "Tag Number", "Tag No", "Fan Tag",
        ],
        "Rated Flow": [
            "Rated Flow", "Air Flow", "Capacity", "Volume Flow", "CFM", "m3/h",
        ],
        "Static Pressure": [
            "Static Pressure", "Total Pressure", "Design Pressure",
        ],
        "Rated Speed": [
            "Rated Speed", "Speed", "RPM",
        ],
        "Rated Power": [
            "Rated Power", "Power", "Motor Power", "BHP",
        ],
    },

    "Rotating_Generator": {
        "Generator Tag Number": [
            "Generator Tag Number", "Tag Number", "Tag No", "Generator Tag",
        ],
        "Rated Power (kVA/MVA)": [
            "Rated Power (kVA/MVA)", "Rated Power", "kVA", "MVA", "Power Rating",
            "Apparent Power",
        ],
        "Rated Voltage": [
            "Rated Voltage", "Voltage", "Voltage Rating", "Nameplate Voltage",
        ],
        "Rated Current": [
            "Rated Current", "Current", "Current Rating", "Nameplate Current",
        ],
        "Frequency": [
            "Frequency", "Rated Frequency", "Hz",
        ],
        "Power Factor": [
            "Power Factor", "PF", "Cos Phi", "Cos\u03c6",
        ],
        "Rated Speed": [
            "Rated Speed", "Speed", "RPM",
        ],
        "Insulation Class": [
            "Insulation Class", "Insulation", "Class",
        ],
    },

    "Rotating_Mixer": {
        "Mixer Tag Number": [
            "Mixer Tag Number", "Tag Number", "Tag No", "Mixer Tag",
        ],
        "Rated Power": [
            "Rated Power", "Motor Power", "Power", "Drive Power",
        ],
        "Rated Speed": [
            "Rated Speed", "Speed", "RPM", "Agitator Speed",
        ],
        "Impeller Type": [
            "Impeller Type", "Impeller Style", "Agitator Type",
        ],
    },

    "Rotating_Motor": {
        "Motor Tag Number": [
            "Motor Tag Number", "Tag Number", "Tag No", "Motor Tag",
        ],
        "Rated Power": [
            "Rated Power", "Power", "Output Power", "kW Rating", "HP Rating",
        ],
        "Rated Voltage": [
            "Rated Voltage", "Voltage", "Voltage Rating",
        ],
        "Rated Current": [
            "Rated Current", "Current", "Full Load Current", "FLC",
        ],
        "Frequency": [
            "Frequency", "Hz", "Rated Frequency",
        ],
        "Rated Speed": [
            "Rated Speed", "Speed", "RPM", "Full Load Speed",
        ],
        "Power Factor": [
            "Power Factor", "PF", "Cos Phi",
        ],
        "Insulation Class": [
            "Insulation Class", "Insulation", "Class",
        ],
        "Protection Class (IP Rating)": [
            "Protection Class (IP Rating)", "IP Rating", "Degree of Protection",
            "Enclosure Protection",
        ],
        "Frame Size": [
            "Frame Size", "Frame", "Motor Frame",
        ],
    },

    "Static_Vessel": {
        "Tag Number": [
            "Tag Number", "Tag No", "Vessel Tag Number", "Equipment Tag",
        ],
        "Vessel Type": [
            "Vessel Type", "Type", "Type of Vessel",
        ],
        "Design Pressure": [
            "Design Pressure", "MAWP", "Maximum Allowable Working Pressure",
        ],
        "Design Temperature": [
            "Design Temperature", "Maximum Allowable Temperature", "MDMT",
            "Minimum Design Metal Temperature",
        ],
        "Volume / Capacity": [
            "Volume / Capacity", "Volume", "Capacity", "Internal Volume",
        ],
        "Shell Material": [
            "Shell Material", "Shell Matl", "Material of Construction",
        ],
        "Corrosion Allowance": [
            "Corrosion Allowance", "CA",
        ],
        "Hydrostatic Test Pressure": [
            "Hydrostatic Test Pressure", "Hydro Test Pressure", "Test Pressure",
        ],
    },

    "Static_Tank": {
        "Tank Tag Number": [
            "Tank Tag Number", "Tag Number", "Tag No",
        ],
        "Tank Type (Atmospheric / Pressure / Cryogenic / Underground / Aboveground)": [
            "Tank Type", "Type of Tank", "Storage Type",
        ],
        "Volume / Capacity": [
            "Volume / Capacity", "Capacity", "Volume", "Nominal Capacity",
        ],
        "Design Pressure": [
            "Design Pressure", "Operating Pressure",
        ],
        "Shell Material": [
            "Shell Material", "Material of Construction", "Shell Matl",
        ],
    },

    "Static_Heat Exchanger": {
        "Heat Exchanger Tag Number": [
            "Heat Exchanger Tag Number", "Tag Number", "Tag No", "HE Tag",
        ],
        "Model / Type (Shell & Tube, Plate, Air Cooler, etc.)": [
            "Model / Type", "Type", "Exchanger Type",
        ],
        "Design Pressure (Shell/Tube)": [
            "Design Pressure (Shell/Tube)", "Design Pressure", "MAWP",
        ],
        "Design Temperature (Shell/Tube)": [
            "Design Temperature (Shell/Tube)", "Design Temperature",
        ],
        "Heat Transfer Area": [
            "Heat Transfer Area", "Surface Area", "Area",
        ],
        "Tube Material": [
            "Tube Material", "Tube Matl",
        ],
        "Shell Material": [
            "Shell Material", "Shell Matl",
        ],
    },

    "Electrical_Transformer": {
        "Transformer Type": [
            "Transformer Type", "Type", "Tag Number", "Tag No",
        ],
        "Rated Power (kVA/MVA)": [
            "Rated Power (kVA/MVA)", "Rated Power", "kVA", "MVA",
        ],
        "Primary Voltage": [
            "Primary Voltage", "HV Voltage", "Rated Primary Voltage",
        ],
        "Secondary Voltage": [
            "Secondary Voltage", "LV Voltage", "Rated Secondary Voltage",
        ],
        "Frequency": [
            "Frequency", "Hz",
        ],
        "Vector Group": [
            "Vector Group", "Connection Symbol", "Winding Connection",
        ],
        "Cooling Type": [
            "Cooling Type", "Cooling Method", "Cooling Class", "ONAN", "ONAF",
        ],
        "Impedance": [
            "Impedance", "Impedance Voltage", "% Impedance",
        ],
    },

    "Instrumentation_PSV": {
        "Valve Tag Number": [
            "Valve Tag Number", "Tag Number", "Tag No", "PSV Tag",
        ],
        "Set Pressure": [
            "Set Pressure", "Relief Set Pressure", "Set Point",
        ],
        "Orifice Size / Designation": [
            "Orifice Size / Designation", "Orifice Size", "Orifice Designation",
            "Orifice Letter",
        ],
        "Inlet Size": [
            "Inlet Size", "Inlet Connection Size",
        ],
        "Outlet Size": [
            "Outlet Size", "Outlet Connection Size",
        ],
    },

    "Instrumentation_Control Valve": {
        "Control Valve Tag Number": [
            "Control Valve Tag Number", "Tag Number", "Tag No", "CV Tag",
        ],
        "Cv / Kv Value": [
            "Cv / Kv Value", "Cv", "Kv", "Valve Coefficient",
        ],
        "Valve Size": [
            "Valve Size", "Size", "Nominal Size",
        ],
        "Actuator Type": [
            "Actuator Type", "Actuator",
        ],
    },

    "Instrumentation_Transmitter": {
        "Transmitter Tag Number": [
            "Transmitter Tag Number", "Tag Number", "Tag No", "Instrument Tag",
        ],
        "Measurement Range": [
            "Measurement Range", "Range", "Calibrated Range",
        ],
        "Output Signal": [
            "Output Signal", "Signal Type", "Output",
        ],
        "Accuracy": [
            "Accuracy", "Accuracy Class",
        ],
    },
}


def get_synonyms(equipment_type, attribute):
    """
    Returns a de-duplicated list of label variations to search for, for a
    given equipment type (Excel sheet name) and attribute name.

    Always includes the attribute name itself, plus any matches from
    GENERIC_SYNONYMS and SPECIFIC_SYNONYMS[equipment_type].
    """
    syns = []

    def _add_all(items):
        for item in items:
            if item not in syns:
                syns.append(item)

    _add_all([attribute])
    _add_all(GENERIC_SYNONYMS.get(attribute, []))
    _add_all(SPECIFIC_SYNONYMS.get(equipment_type, {}).get(attribute, []))

    return syns
