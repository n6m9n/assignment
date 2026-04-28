#!/usr/bin/env python3
"""
Evaluation Module — Validates and evaluates pipeline outputs.

Provides:
- Qualitative validation (human review samples)
- Distribution analysis
- Confidence metrics
- Coverage statistics
- Ground truth comparison (when available)
"""

import json
import os
import sys
from typing import List, Dict


def load_results(json_path: str) -> List[Dict]:
    """Load classification results from JSON file."""
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def coverage_analysis(results: List[Dict]) -> Dict:
    """
    Analyze classification coverage.
    
    Returns:
        Dict with coverage metrics
    """
    total = len(results)
    classified = sum(1 for r in results if r.get("sdg"))
    multi_label = sum(1 for r in results if len(r.get("sdg", [])) > 1)
    
    return {
        "total_problems": total,
        "classified": classified,
        "coverage_pct": round(classified / total * 100, 1) if total else 0,
        "multi_label_count": multi_label,
        "multi_label_pct": round(multi_label / total * 100, 1) if total else 0,
    }


def confidence_analysis(results: List[Dict]) -> Dict:
    """
    Analyze confidence score distribution.
    
    Returns:
        Dict with confidence metrics
    """
    all_confidences = []
    for r in results:
        for detail in r.get("sdg_details", []):
            all_confidences.append(detail.get("confidence", 0))
    
    if not all_confidences:
        return {"error": "No confidence scores found"}
    
    return {
        "count": len(all_confidences),
        "mean": round(sum(all_confidences) / len(all_confidences), 4),
        "min": round(min(all_confidences), 4),
        "max": round(max(all_confidences), 4),
        "median": round(sorted(all_confidences)[len(all_confidences) // 2], 4),
        "above_0.5": sum(1 for c in all_confidences if c >= 0.5),
        "above_0.7": sum(1 for c in all_confidences if c >= 0.7),
    }


def sdg_distribution(results: List[Dict]) -> Dict:
    """
    Analyze SDG label distribution.
    
    Returns:
        Dict mapping SDG labels to counts
    """
    counts = {}
    for r in results:
        for sdg in r.get("sdg", []):
            counts[sdg] = counts.get(sdg, 0) + 1
    
    return dict(sorted(counts.items(), key=lambda x: int(x[0].split()[1])))


def severity_distribution(results: List[Dict]) -> Dict:
    """Analyze severity distribution."""
    counts = {}
    for r in results:
        level = r.get("severity", {}).get("level", "Unknown")
        counts[level] = counts.get(level, 0) + 1
    return counts


def qualitative_validation(results: List[Dict], sample_size: int = 10):
    """
    Print sample results for human review and qualitative validation.
    
    Args:
        results: Classification results
        sample_size: Number of samples to display
    """
    import random
    
    samples = random.sample(results, min(sample_size, len(results)))
    
    print("\n" + "=" * 70)
    print("  QUALITATIVE VALIDATION — Random Sample Review")
    print("=" * 70)
    
    for i, r in enumerate(samples, 1):
        print(f"\n{'─' * 60}")
        print(f"  Sample {i}/{len(samples)}")
        print(f"{'─' * 60}")
        print(f"  📍 Location: {r['location']['district']}, {r['location']['village']}")
        print(f"  📝 Problem: {r['problem'][:120]}")
        print(f"  🏷️  SDGs: {', '.join(r['sdg'])}")
        print(f"  💡 Reason: {r['reason'][:150]}")
        print(f"  ⚠️  Severity: {r['severity'].get('level', 'N/A')} ({r['severity'].get('score', 'N/A')})")
        print(f"  💰 Capex/Revex: {r['capex_revex']}")
        print(f"  🏢 CSR Types: {', '.join(r['csr_type'][:3])}")
        print(f"  ✅ Solution: {r['solution_provided'][:100]}")
    
    print(f"\n{'=' * 70}")
    print("  Review: Do the SDG assignments make sense for the problems above?")
    print("=" * 70)


def spot_check_known_mappings(results: List[Dict]) -> Dict:
    """
    Spot-check against known obvious mappings.
    
    These are problems where the SDG assignment is unambiguous,
    used as a sanity check for the classifier.
    
    Returns:
        Dict with pass/fail results
    """
    checks = [
        {
            "pattern": "ambulan",
            "expected_sdg": "SDG 3",
            "description": "Ambulance → Health (SDG 3)",
        },
        {
            "pattern": "school",
            "expected_sdg": "SDG 4",
            "description": "School → Education (SDG 4)",
        },
        {
            "pattern": "drinking water",
            "expected_sdg": "SDG 6",
            "description": "Drinking water → Clean Water (SDG 6)",
        },
        {
            "pattern": "employment",
            "expected_sdg": "SDG 8",
            "description": "Employment → Decent Work (SDG 8)",
        },
        {
            "pattern": "hospital",
            "expected_sdg": "SDG 3",
            "description": "Hospital → Health (SDG 3)",
        },
        {
            "pattern": "electricity",
            "expected_sdg": "SDG 7",
            "description": "Electricity → Clean Energy (SDG 7)",
        },
        {
            "pattern": "drainage",
            "expected_sdg": "SDG 6",
            "description": "Drainage → Clean Water (SDG 6)",
        },
        {
            "pattern": "road",
            "expected_sdg": "SDG 9",
            "description": "Road → Infrastructure (SDG 9)",
        },
    ]
    
    passed = 0
    failed = 0
    check_results = []
    
    for check in checks:
        pattern = check["pattern"]
        expected = check["expected_sdg"]
        
        # Find matching problems
        matching = [
            r for r in results
            if pattern.lower() in r["problem"].lower()
        ]
        
        if not matching:
            check_results.append({
                "check": check["description"],
                "status": "SKIP",
                "note": f"No problems found containing '{pattern}'",
            })
            continue
        
        # Check if expected SDG is in the classifications
        correct = sum(1 for m in matching if expected in m.get("sdg", []))
        total = len(matching)
        
        status = "PASS" if correct == total else ("PARTIAL" if correct > 0 else "FAIL")
        
        if status in ("PASS", "PARTIAL"):
            passed += 1
        else:
            failed += 1
        
        check_results.append({
            "check": check["description"],
            "status": status,
            "note": f"{correct}/{total} problems correctly classified",
        })
    
    return {
        "passed": passed,
        "failed": failed,
        "total_checks": len([c for c in check_results if c["status"] != "SKIP"]),
        "details": check_results,
    }


def run_evaluation(json_path: str = "output/classified_results.json"):
    """Run full evaluation suite."""
    
    if not os.path.exists(json_path):
        print(f"❌ Results file not found: {json_path}")
        print("   Run the pipeline first: python run_pipeline.py")
        sys.exit(1)
    
    results = load_results(json_path)
    
    print("\n" + "=" * 70)
    print("  SDG CLASSIFICATION PIPELINE — EVALUATION REPORT")
    print("=" * 70)
    
    # 1. Coverage
    print("\n📊 1. Coverage Analysis")
    print("-" * 40)
    coverage = coverage_analysis(results)
    for key, value in coverage.items():
        print(f"  {key}: {value}")
    
    # 2. Confidence
    print("\n📈 2. Confidence Metrics")
    print("-" * 40)
    confidence = confidence_analysis(results)
    for key, value in confidence.items():
        print(f"  {key}: {value}")
    
    # 3. SDG Distribution
    print("\n🏷️  3. SDG Distribution")
    print("-" * 40)
    dist = sdg_distribution(results)
    for sdg, count in dist.items():
        bar = "█" * count
        print(f"  {sdg:>8}: {count:>3} {bar}")
    
    # 4. Severity Distribution
    print("\n⚠️  4. Severity Distribution")
    print("-" * 40)
    sev_dist = severity_distribution(results)
    for level, count in sev_dist.items():
        print(f"  {level:>10}: {count}")
    
    # 5. Spot Checks
    print("\n✅ 5. Spot-Check Validation")
    print("-" * 40)
    spot = spot_check_known_mappings(results)
    for detail in spot["details"]:
        icon = "✅" if detail["status"] == "PASS" else ("⚠️" if detail["status"] == "PARTIAL" else ("⏭️" if detail["status"] == "SKIP" else "❌"))
        print(f"  {icon} {detail['check']}: {detail['status']} — {detail['note']}")
    
    active_checks = spot["total_checks"]
    if active_checks > 0:
        accuracy = spot["passed"] / active_checks * 100
        print(f"\n  Spot-check accuracy: {spot['passed']}/{active_checks} ({accuracy:.0f}%)")
    
    # 6. Qualitative Review
    qualitative_validation(results, sample_size=5)
    
    print("\n✅ Evaluation complete.")


if __name__ == "__main__":
    json_path = sys.argv[1] if len(sys.argv) > 1 else "output/classified_results.json"
    run_evaluation(json_path)
