"""
Preprocessor Module — Text cleaning, normalization, and deduplication.

Cleans raw survey text for better classification accuracy.
"""

import re
from typing import List, Dict, Tuple


def clean_text(text: str) -> str:
    """
    Clean and normalize a text string.
    
    Operations:
    - Lowercase
    - Remove special characters (keep alphanumeric, spaces, basic punctuation)
    - Normalize whitespace
    - Remove line break artifacts
    
    Args:
        text: Raw text string
    
    Returns:
        Cleaned text string
    """
    if not text:
        return ""
    
    # Replace literal \n and \r with spaces
    text = text.replace("\\n", " ").replace("\\r", " ")
    text = text.replace("\n", " ").replace("\r", " ")
    
    # Remove non-breaking spaces and other unicode artifacts
    text = text.replace("\xa0", " ")
    
    # Remove numbering at start of lines (e.g., "1. ", "2- ")
    text = re.sub(r'\d+[\.\-\)]\s*', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\.\,\-\/\(\)]', ' ', text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Lowercase
    text = text.lower()
    
    return text


def enrich_text(record: Dict) -> str:
    """
    Combine gap_analysis and solution fields for richer classification context.
    
    The solution text often contains additional clues about what SDG the
    problem maps to (e.g., "need ambulance" → health, "build library" → education).
    
    Args:
        record: Record dict with gap_analysis and solution fields
    
    Returns:
        Combined and cleaned text
    """
    parts = []
    if record.get("gap_analysis"):
        parts.append(record["gap_analysis"])
    if record.get("solution"):
        parts.append(record["solution"])
    if record.get("intervention"):
        parts.append(record["intervention"])
    
    combined = " . ".join(parts)
    return clean_text(combined)


def deduplicate(records: List[Dict], threshold: float = 0.9) -> Tuple[List[Dict], int]:
    """
    Remove near-duplicate records based on text similarity.
    
    Uses simple Jaccard similarity on word sets for efficiency.
    
    Args:
        records: List of record dicts
        threshold: Similarity threshold above which records are considered duplicates
    
    Returns:
        Tuple of (deduplicated records, count of removed duplicates)
    """
    if not records:
        return records, 0
    
    unique = []
    seen_texts = []
    removed = 0
    
    for record in records:
        text = clean_text(record.get("gap_analysis", ""))
        words = set(text.split())
        
        is_duplicate = False
        for seen_words in seen_texts:
            if not words or not seen_words:
                continue
            intersection = words & seen_words
            union = words | seen_words
            jaccard = len(intersection) / len(union) if union else 0
            if jaccard >= threshold:
                is_duplicate = True
                removed += 1
                break
        
        if not is_duplicate:
            seen_texts.append(words)
            unique.append(record)
    
    return unique, removed


def _is_valid_problem(text: str) -> bool:
    """
    Check if a problem statement contains a real, classifiable problem.
    
    Filters out placeholder text, empty entries, and non-problem entries.
    """
    if not text or len(text.strip()) < 5:
        return False
    
    invalid_patterns = [
        "not mentioned",
        "no problem",
        "n/a",
        "nil",
        "none",
        "to be updated",
        "under review",
        "data not available",
        "information not available",
    ]
    
    text_lower = text.strip().lower()
    for pattern in invalid_patterns:
        if pattern in text_lower and len(text_lower) < 60:
            return False
    
    return True


def preprocess_records(records: List[Dict]) -> List[Dict]:
    """
    Full preprocessing pipeline for records.
    
    Args:
        records: Raw records from data loader
    
    Returns:
        Preprocessed records with cleaned text fields
    """
    # Step 1: Filter invalid/placeholder entries
    valid_records = []
    invalid_count = 0
    for record in records:
        if _is_valid_problem(record.get("gap_analysis", "")):
            valid_records.append(record)
        else:
            invalid_count += 1
    
    if invalid_count > 0:
        print(f"  ✓ Filtered {invalid_count} invalid/empty entries")
    
    # Step 2: Clean text fields
    for record in valid_records:
        record["gap_analysis_clean"] = clean_text(record.get("gap_analysis", ""))
        record["solution_clean"] = clean_text(record.get("solution", ""))
        record["enriched_text"] = enrich_text(record)
    
    # Step 3: Deduplicate
    deduped, removed_count = deduplicate(valid_records)
    
    if removed_count > 0:
        print(f"  ✓ Removed {removed_count} near-duplicate entries")
    else:
        print(f"  ✓ No duplicates found")
    
    print(f"  ✓ Preprocessed {len(deduped)} records")
    return deduped
