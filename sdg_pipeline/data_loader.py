"""
Data Loader Module — Reads Excel survey data into structured records.

Handles the non-standard header layout of the MH HSA survey Excel file
where row 3 contains the actual column headers.
"""

import openpyxl
from typing import List, Dict, Optional


def load_excel(filepath: str, header_row: int = 3) -> List[Dict]:
    """
    Load problem statements from Excel file.
    
    Args:
        filepath: Path to the Excel file
        header_row: Row number containing headers (1-indexed)
    
    Returns:
        List of dictionaries with extracted fields
    """
    wb = openpyxl.load_workbook(filepath)
    ws = wb[wb.sheetnames[0]]
    
    # Column mapping based on the actual data structure
    # Row 3 headers: MH District, Village/town/ward, Name, Gap Analysis,
    #                Solution provided, Recommended Intervention, Capex/Revex,
    #                UNDP-SDG/Thematic Area, Priority Level
    col_map = {
        "district": 1,       # Column A
        "village": 2,        # Column B
        "person": 3,         # Column C
        "gap_analysis": 4,   # Column D — the problem statement
        "solution": 5,       # Column E — solution provided in FR report
        "intervention": 6,   # Column F — recommended intervention
        "capex_revex": 7,    # Column G
        "sdg_existing": 8,   # Column H — existing SDG (mostly empty)
        "priority": 9,       # Column I — existing priority (mostly empty)
    }
    
    records = []
    data_start_row = header_row + 1  # Data starts after headers
    
    for row_idx in range(data_start_row, ws.max_row + 1):
        row_data = {}
        for field, col_idx in col_map.items():
            cell_value = ws.cell(row=row_idx, column=col_idx).value
            row_data[field] = str(cell_value).strip() if cell_value else ""
        
        # Skip rows where gap_analysis (problem statement) is empty
        if not row_data["gap_analysis"] or row_data["gap_analysis"] == "None":
            continue
        
        row_data["row_number"] = row_idx
        records.append(row_data)
    
    wb.close()
    print(f"  ✓ Loaded {len(records)} problem statements from {filepath}")
    return records


def validate_records(records: List[Dict]) -> List[Dict]:
    """
    Validate loaded records and report any issues.
    
    Args:
        records: List of record dicts from load_excel
    
    Returns:
        Validated records (unchanged, but with validation report printed)
    """
    issues = []
    for i, rec in enumerate(records):
        if len(rec["gap_analysis"]) < 10:
            issues.append(f"  ⚠ Row {rec['row_number']}: Very short problem text: '{rec['gap_analysis']}'")
        if not rec["district"]:
            issues.append(f"  ⚠ Row {rec['row_number']}: Missing district")
    
    if issues:
        print(f"  ⚠ Found {len(issues)} data quality issues:")
        for issue in issues[:5]:  # Show first 5
            print(issue)
        if len(issues) > 5:
            print(f"  ... and {len(issues) - 5} more")
    else:
        print("  ✓ All records passed validation")
    
    return records
