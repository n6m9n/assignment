"""
Output Writer Module — Generates JSON, enriched Excel, and markdown report outputs.
"""

import json
import os
from datetime import datetime
from typing import List, Dict
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side


def write_json(results: List[Dict], output_path: str):
    """
    Write classification results as structured JSON.
    
    Output format per entry:
    {
        "problem": "...",
        "location": {"district": "...", "village": "..."},
        "sdg": ["SDG 3", "SDG 6"],
        "sdg_details": [...],
        "reason": "...",
        "csr_type": ["Pharma Companies", ...],
        "recommended_actions": [...],
        "severity": {"score": 0.75, "level": "High"},
        "capex_revex": "Capex",
        "confidence": 0.82
    }
    
    Args:
        results: List of fully processed result dicts
        output_path: Path to write JSON file
    """
    output = []
    for r in results:
        csr_data = r.get("csr", {})
        matched_companies = csr_data.get("matched_companies", [])
        
        # Build concise company entries for JSON
        csr_companies_detail = []
        for mc in matched_companies[:5]:
            csr_companies_detail.append({
                "company": mc.get("company", ""),
                "sector": mc.get("sector", ""),
                "relevance_score": mc.get("relevance_score", 0),
                "why_relevant": mc.get("why_relevant", ""),
                "key_activities": mc.get("key_activities", [])[:3],
                "budget_range": mc.get("budget_range", "N/A"),
            })
        
        entry = {
            "problem": r["gap_analysis"],
            "location": {
                "district": r.get("district", ""),
                "village": r.get("village", ""),
            },
            "person": r.get("person", ""),
            "sdg": [c["sdg_label"] for c in r["classifications"]],
            "sdg_details": [
                {
                    "sdg": c["sdg_label"],
                    "name": c["sdg_name"],
                    "confidence": c["confidence"],
                    "reason": c.get("reason", ""),
                }
                for c in r["classifications"]
            ],
            "reason": r["classifications"][0].get("reason", "") if r["classifications"] else "",
            "csr_type": csr_data.get("csr_company_types", []),
            "csr_companies": csr_companies_detail,
            "recommended_actions": csr_data.get("recommended_actions", []),
            "retrieval_method": csr_data.get("retrieval_method", ""),
            "severity": r.get("severity", {}),
            "capex_revex": r.get("capex_revex", ""),
            "solution_provided": r.get("solution", ""),
        }
        output.append(entry)
    
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"  ✓ JSON output written to {output_path}")


def write_enriched_excel(results: List[Dict], output_path: str):
    """
    Write enriched Excel with original data + SDG classification + CSR mapping.
    
    Args:
        results: List of fully processed result dicts
        output_path: Path to write Excel file
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "SDG Classification Results"
    
    # ── Styles ──
    header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    cell_alignment = Alignment(vertical="top", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    
    # Severity color fills
    severity_fills = {
        "Critical": PatternFill(start_color="E74C3C", end_color="E74C3C", fill_type="solid"),
        "High": PatternFill(start_color="E67E22", end_color="E67E22", fill_type="solid"),
        "Medium": PatternFill(start_color="F1C40F", end_color="F1C40F", fill_type="solid"),
        "Low": PatternFill(start_color="27AE60", end_color="27AE60", fill_type="solid"),
    }
    
    # ── Headers ──
    headers = [
        "S.No", "District", "Village", "Person",
        "Gap Analysis (Problem)", "Solution Provided",
        "UNDP-SDG Classification", "SDG Confidence",
        "Reason / Explanation",
        "Severity Score", "Severity Level",
        "Capex / Revex",
        "CSR Company Types", "Recommended CSR Actions",
    ]
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # ── Data Rows ──
    for row_idx, r in enumerate(results, 2):
        classifications = r.get("classifications", [])
        sdg_labels = ", ".join(c["sdg_label"] for c in classifications)
        sdg_confidence = ", ".join("{:.2f}".format(c['confidence']) for c in classifications)
        reasons = " | ".join(c.get("reason", "") for c in classifications)
        csr = r.get("csr", {})
        csr_companies = ", ".join(csr.get("csr_company_types", [])[:5])
        csr_actions = ", ".join(csr.get("recommended_actions", [])[:3])
        severity = r.get("severity", {})
        
        row_data = [
            row_idx - 1,
            r.get("district", ""),
            r.get("village", ""),
            r.get("person", ""),
            r.get("gap_analysis", ""),
            r.get("solution", ""),
            sdg_labels,
            sdg_confidence,
            reasons,
            severity.get("score", ""),
            severity.get("level", ""),
            r.get("capex_revex", ""),
            csr_companies,
            csr_actions,
        ]
        
        for col, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col, value=value)
            cell.alignment = cell_alignment
            cell.border = thin_border
        
        # Color-code severity
        severity_level = severity.get("level", "")
        if severity_level in severity_fills:
            ws.cell(row=row_idx, column=11).fill = severity_fills[severity_level]
            if severity_level in ("Critical", "High"):
                ws.cell(row=row_idx, column=11).font = Font(color="FFFFFF", bold=True)
    
    # ── Column Widths ──
    col_widths = [6, 14, 14, 18, 45, 35, 22, 14, 50, 10, 12, 14, 35, 35]
    for col, width in enumerate(col_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width
    
    # ── Freeze Header ──
    ws.freeze_panes = "A2"
    
    # ── Auto-filter ──
    ws.auto_filter.ref = ws.dimensions
    
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    wb.save(output_path)
    print(f"  ✓ Enriched Excel written to {output_path}")


def write_summary_report(results: List[Dict], output_path: str):
    """
    Generate a markdown summary report with statistics and insights.
    
    Args:
        results: List of fully processed result dicts
        output_path: Path to write markdown file
    """
    total = len(results)
    
    # SDG distribution
    sdg_counts = {}
    for r in results:
        for c in r.get("classifications", []):
            label = c["sdg_label"]
            sdg_counts[label] = sdg_counts.get(label, 0) + 1
    
    # Severity distribution
    severity_counts = {}
    for r in results:
        level = r.get("severity", {}).get("level", "Unknown")
        severity_counts[level] = severity_counts.get(level, 0) + 1
    
    # District distribution
    district_counts = {}
    for r in results:
        district = r.get("district", "Unknown")
        district_counts[district] = district_counts.get(district, 0) + 1
    
    # Average confidence
    all_confidences = []
    for r in results:
        for c in r.get("classifications", []):
            all_confidences.append(c["confidence"])
    avg_conf = sum(all_confidences) / len(all_confidences) if all_confidences else 0
    
    # Capex/Revex distribution
    capex_counts = {}
    for r in results:
        cr = r.get("capex_revex", "Unknown")
        capex_counts[cr] = capex_counts.get(cr, 0) + 1
    
    # Build report
    lines = [
        f"# SDG Classification & CSR Mapping — Summary Report",
        f"",
        f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Total Problems Analyzed**: {total}  ",
        f"**Average Confidence Score**: {avg_conf:.3f}  ",
        f"",
        f"---",
        f"",
        f"## SDG Distribution",
        f"",
        f"| SDG | Count | Percentage |",
        f"|-----|-------|------------|",
    ]
    
    for sdg_label in sorted(sdg_counts.keys(), key=lambda x: int(x.split()[1])):
        count = sdg_counts[sdg_label]
        pct = (count / total) * 100
        bar = "█" * int(pct / 3)
        lines.append(f"| {sdg_label} | {count} | {pct:.1f}% {bar} |")
    
    lines.extend([
        f"",
        f"---",
        f"",
        f"## Severity Distribution",
        f"",
        f"| Level | Count | Percentage |",
        f"|-------|-------|------------|",
    ])
    
    for level in ["Critical", "High", "Medium", "Low"]:
        count = severity_counts.get(level, 0)
        pct = (count / total) * 100 if total else 0
        lines.append(f"| {level} | {count} | {pct:.1f}% |")
    
    lines.extend([
        f"",
        f"---",
        f"",
        f"## District Distribution",
        f"",
        f"| District | Problems | Percentage |",
        f"|----------|----------|------------|",
    ])
    
    for district, count in sorted(district_counts.items(), key=lambda x: -x[1]):
        pct = (count / total) * 100
        lines.append(f"| {district} | {count} | {pct:.1f}% |")
    
    lines.extend([
        f"",
        f"---",
        f"",
        f"## Capex / Revex Breakdown",
        f"",
        f"| Type | Count | Percentage |",
        f"|------|-------|------------|",
    ])
    
    for cr_type, count in sorted(capex_counts.items(), key=lambda x: -x[1]):
        pct = (count / total) * 100
        lines.append(f"| {cr_type} | {count} | {pct:.1f}% |")
    
    # Top 5 sample classifications
    lines.extend([
        f"",
        f"---",
        f"",
        f"## Sample Classifications (Top 5)",
        f"",
    ])
    
    for i, r in enumerate(results[:5], 1):
        cls = r.get("classifications", [{}])
        lines.extend([
            f"### {i}. {r.get('district', 'Unknown')} — {r.get('village', 'Unknown')}",
            f"",
            "**Problem**: {}  ".format(r.get('gap_analysis', 'N/A')),
            "**SDGs**: {}  ".format(', '.join(c['sdg_label'] for c in cls)),
            "**Confidence**: {}  ".format(', '.join("{:.2f}".format(c['confidence']) for c in cls)),
            "**Reason**: {}  ".format(cls[0].get('reason', 'N/A') if cls else 'N/A'),
            "**Severity**: {} ({})  ".format(r.get('severity', {}).get('level', 'N/A'), r.get('severity', {}).get('score', 'N/A')),
            f"**Capex/Revex**: {r.get('capex_revex', 'N/A')}  ",
            f"**CSR Types**: {', '.join(r.get('csr', {}).get('csr_company_types', [])[:3])}  ",
            f"",
        ])
    
    report = "\n".join(lines)
    
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)
    
    print(f"  ✓ Summary report written to {output_path}")
