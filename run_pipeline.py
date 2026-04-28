#!/usr/bin/env python3
"""
SDG Classification & CSR Mapping Pipeline — Main Entry Point

Usage:
    python run_pipeline.py                                    # Use default input file
    python run_pipeline.py --input data.xlsx                  # Custom input
    python run_pipeline.py --threshold 0.25 --max-sdgs 4      # Custom params
    python run_pipeline.py --no-embeddings                    # Keyword-only mode (faster)
"""

import argparse
import os
import sys
import time
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sdg_pipeline.data_loader import load_excel, validate_records
from sdg_pipeline.preprocessor import preprocess_records
from sdg_pipeline.classifier import SDGClassifier
from sdg_pipeline.explainer import explain_all_records
from sdg_pipeline.severity_scorer import score_severity
from sdg_pipeline.csr_mapper import map_csr, get_capex_revex, CSRRetriever
from sdg_pipeline.output_writer import write_json, write_enriched_excel, write_summary_report


def run_pipeline(
    input_file: str,
    output_dir: str = "output",
    threshold: float = 0.30,
    max_sdgs: int = 3,
    use_embeddings: bool = True,
    use_llm: bool = True,
):
    """
    Run the full SDG classification pipeline.
    
    Pipeline stages:
    1. Load data from Excel
    2. Preprocess and clean text
    3. Classify into SDGs (keyword + embedding)
    4. Generate explanations
    5. Score severity
    6. Map to CSR actions
    7. Write outputs
    
    Args:
        input_file: Path to input Excel file
        output_dir: Directory for output files
        threshold: Minimum confidence threshold for SDG assignment
        max_sdgs: Maximum number of SDGs per problem
        use_embeddings: Whether to use sentence embeddings
    """
    start_time = time.time()
    
    print("=" * 70)
    print("  SDG CLASSIFICATION & CSR MAPPING PIPELINE")
    print("=" * 70)
    print()
    
    # ── Stage 1: Load Data ──────────────────────────────────────────────────
    print("📂 Stage 1: Loading Data")
    print("-" * 40)
    records = load_excel(input_file)
    records = validate_records(records)
    print()
    
    # ── Stage 2: Preprocessing ──────────────────────────────────────────────
    print("🧹 Stage 2: Preprocessing")
    print("-" * 40)
    records = preprocess_records(records)
    print()
    
    # ── Stage 3: SDG Classification ─────────────────────────────────────────
    print("🏷️  Stage 3: SDG Classification")
    print("-" * 40)
    classifier = SDGClassifier(use_embeddings=use_embeddings)
    
    # Extract enriched texts for batch classification
    texts = [r["enriched_text"] for r in records]
    all_classifications = classifier.classify_batch(
        texts, threshold=threshold, max_sdgs=max_sdgs
    )
    
    # Attach classifications to records
    for record, classifications in zip(records, all_classifications):
        record["classifications"] = classifications
    
    classified_count = sum(1 for r in records if r["classifications"])
    print(f"  ✓ Classified {classified_count}/{len(records)} problems")
    print()
    
    # ── Stage 4: Explanation Generation ─────────────────────────────────────
    print("💡 Stage 4: Generating Explanations")
    print("-" * 40)
    records = explain_all_records(records, use_llm=use_llm)
    print()
    
    # ── Stage 5: Severity Scoring ───────────────────────────────────────────
    print("⚠️  Stage 5: Severity Scoring")
    print("-" * 40)
    for record in records:
        record["severity"] = score_severity(record["enriched_text"])
    
    severity_dist = {}
    for r in records:
        level = r["severity"]["level"]
        severity_dist[level] = severity_dist.get(level, 0) + 1
    print(f"  ✓ Severity distribution: {severity_dist}")
    print()
    
    # ── Stage 6: CSR Mapping (RAG) ──────────────────────────────────────────
    print("🏢 Stage 6: CSR Mapping (RAG-based)")
    print("-" * 40)
    
    # Build RAG index using the same embedding model as the classifier
    csr_retriever = CSRRetriever(model=classifier.model)
    
    for record in records:
        record["csr"] = map_csr(
            record["classifications"],
            problem_text=record["enriched_text"],
            retriever=csr_retriever,
        )
        record["capex_revex"] = get_capex_revex(
            record["classifications"], record["enriched_text"]
        )
    print(f"  ✓ Mapped CSR actions for {len(records)} problems (RAG retrieval)")
    print()
    
    # ── Stage 7: Output Generation ──────────────────────────────────────────
    print("📝 Stage 7: Writing Outputs")
    print("-" * 40)
    os.makedirs(output_dir, exist_ok=True)
    
    json_path = os.path.join(output_dir, "classified_results.json")
    excel_path = os.path.join(output_dir, "enriched_output.xlsx")
    report_path = os.path.join(output_dir, "summary_report.md")
    
    write_json(records, json_path)
    write_enriched_excel(records, excel_path)
    write_summary_report(records, report_path)
    print()
    
    # ── Summary ─────────────────────────────────────────────────────────────
    elapsed = time.time() - start_time
    print("=" * 70)
    print("  ✅ PIPELINE COMPLETE")
    print("=" * 70)
    print(f"  Total problems processed: {len(records)}")
    print(f"  Time elapsed: {elapsed:.2f}s")
    print(f"  Outputs:")
    print(f"    📄 JSON:   {json_path}")
    print(f"    📊 Excel:  {excel_path}")
    print(f"    📋 Report: {report_path}")
    print()
    
    # Print a few sample results
    print("  ── Sample Results ──")
    for i, r in enumerate(records[:3], 1):
        cls = r["classifications"]
        problem_preview = r['gap_analysis'][:80]
        sdg_labels = ', '.join(c['sdg_label'] for c in cls)
        conf_scores = ', '.join("{:.2f}".format(c['confidence']) for c in cls)
        sev_level = r['severity']['level']
        sev_score = r['severity']['score']
        print(f"\n  [{i}] {problem_preview}...")
        print(f"      SDGs: {sdg_labels}")
        print(f"      Confidence: {conf_scores}")
        print(f"      Severity: {sev_level} ({sev_score})")
        print(f"      Capex/Revex: {r['capex_revex']}")
        if cls:
            reason_preview = cls[0].get('reason', 'N/A')[:100]
            print(f"      Reason: {reason_preview}...")
    
    return records


def main():
    parser = argparse.ArgumentParser(
        description="SDG Classification & CSR Mapping Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_pipeline.py
  python run_pipeline.py --input data.xlsx --output results/
  python run_pipeline.py --threshold 0.25 --max-sdgs 4
  python run_pipeline.py --no-embeddings
        """,
    )
    parser.add_argument(
        "--input", "-i",
        default="MH HSA_FR reports_For reference.xlsx",
        help="Path to input Excel file (default: MH HSA_FR reports_For reference.xlsx)",
    )
    parser.add_argument(
        "--output", "-o",
        default="output",
        help="Output directory (default: output/)",
    )
    parser.add_argument(
        "--threshold", "-t",
        type=float, default=0.30,
        help="Confidence threshold for SDG assignment (default: 0.30)",
    )
    parser.add_argument(
        "--max-sdgs", "-m",
        type=int, default=3,
        help="Maximum SDGs per problem (default: 3)",
    )
    parser.add_argument(
        "--no-embeddings",
        action="store_true",
        help="Use keyword-only mode (faster, no model download)",
    )
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Use template explanations instead of local LLM (much faster)",
    )
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"❌ Error: Input file not found: {args.input}")
        sys.exit(1)
    
    run_pipeline(
        input_file=args.input,
        output_dir=args.output,
        threshold=args.threshold,
        max_sdgs=args.max_sdgs,
        use_embeddings=not args.no_embeddings,
        use_llm=not args.no_llm,
    )


if __name__ == "__main__":
    main()
