"""
Severity Scorer Module — Assigns urgency scores to problem statements.

Scores each problem on a 0-1 scale based on:
- Urgency keywords (emergency, no, lack, etc.)
- Scope indicators (entire village, all residents)
- Distance/travel challenges
"""

import re
from typing import Dict
from .config import SEVERITY_KEYWORDS, SEVERITY_WEIGHTS


def score_severity(text: str) -> Dict:
    """
    Score the severity/urgency of a problem statement.
    
    Args:
        text: Preprocessed problem text (lowercase)
    
    Returns:
        Dict with score (0-1), level label, and matched indicators
    """
    text_lower = text.lower()
    
    matched_indicators = []
    level_scores = []
    
    for level, keywords in SEVERITY_KEYWORDS.items():
        weight = SEVERITY_WEIGHTS[level]
        for keyword in keywords:
            if keyword in text_lower:
                matched_indicators.append({
                    "keyword": keyword,
                    "level": level,
                    "weight": weight,
                })
                level_scores.append(weight)
    
    # Compute final score
    if not level_scores:
        score = 0.25  # Default low severity
    else:
        # Use max severity found + small bonus for multiple indicators
        max_score = max(level_scores)
        count_bonus = min(0.15, 0.03 * (len(level_scores) - 1))
        score = min(0.95, max_score + count_bonus)
    
    # Add distance-based scoring
    distance_match = re.search(r'(\d+)\s*(?:km|kms|kilomet)', text_lower)
    if distance_match:
        distance = int(distance_match.group(1))
        if distance >= 20:
            score = min(0.95, score + 0.15)
        elif distance >= 10:
            score = min(0.95, score + 0.10)
        elif distance >= 5:
            score = min(0.95, score + 0.05)
        matched_indicators.append({
            "keyword": f"travel {distance} km",
            "level": "distance",
            "weight": 0.1,
        })
    
    # Determine level label
    if score >= 0.8:
        level = "Critical"
    elif score >= 0.6:
        level = "High"
    elif score >= 0.4:
        level = "Medium"
    else:
        level = "Low"
    
    return {
        "score": round(score, 3),
        "level": level,
        "matched_indicators": matched_indicators[:5],  # Top 5
    }


def score_batch(texts: list) -> list:
    """
    Score severity for a batch of texts.
    
    Args:
        texts: List of problem texts
    
    Returns:
        List of severity dicts
    """
    return [score_severity(text) for text in texts]
