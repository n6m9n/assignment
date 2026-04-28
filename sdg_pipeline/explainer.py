"""
Explainer Module — Generates contextual explanations using a local LLM (Ollama).

Uses a small local language model (qwen2.5:1.5b via Ollama) to generate
problem-specific, contextual explanations for each SDG classification.
Falls back to template-based explanations if Ollama is unavailable.

Performance: Uses parallel threading (4 workers) to speed up generation.
"""

import json
import re
import sys
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Optional
from .config import SDG_DEFINITIONS


# ── Ollama Configuration ─────────────────────────────────────────────────────

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:1.5b"
OLLAMA_TIMEOUT = 30  # seconds per request
MAX_WORKERS = 4  # parallel Ollama calls


def _check_ollama_available() -> bool:
    """Check if Ollama server is running and model is available."""
    try:
        req = urllib.request.Request(
            "http://localhost:11434/api/tags",
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode())
            models = [m.get("name", "") for m in data.get("models", [])]
            return any(OLLAMA_MODEL.split(":")[0] in m for m in models)
    except Exception:
        return False


def _call_ollama(prompt: str, max_tokens: int = 80) -> Optional[str]:
    """
    Call Ollama API to generate text.
    
    Args:
        prompt: The prompt to send
        max_tokens: Maximum tokens to generate (kept short for speed)
    
    Returns:
        Generated text, or None if failed
    """
    try:
        payload = json.dumps({
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": max_tokens,
                "top_p": 0.9,
            },
        }).encode("utf-8")
        
        req = urllib.request.Request(
            OLLAMA_URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        
        with urllib.request.urlopen(req, timeout=OLLAMA_TIMEOUT) as resp:
            result = json.loads(resp.read().decode())
            return result.get("response", "").strip()
    
    except Exception:
        return None


def _build_prompt(problem_text: str, sdg_num: int, sdg_name: str,
                  sdg_description: str) -> str:
    """Build a concise prompt for the local LLM."""
    return (
        f"Problem: \"{problem_text}\"\n"
        f"SDG {sdg_num} - {sdg_name}: {sdg_description}\n\n"
        f"In 2 sentences, explain why this problem falls under SDG {sdg_num}. "
        f"Be specific about the human impact. No bullet points."
    )


# ── Template-based fallback ──────────────────────────────────────────────────

_FALLBACK_TEMPLATES = {
    1: "This problem reflects economic deprivation and lack of access to social protection, directly relating to SDG 1's goal to end poverty in all its forms.",
    2: "Food insecurity and nutritional challenges in this community are central to SDG 2's mission to end hunger and ensure food security for all.",
    3: "The gap in healthcare access and medical infrastructure directly threatens community well-being, which SDG 3 seeks to protect and promote.",
    4: "Limited access to quality education and learning resources undermines the community's development potential, which SDG 4 aims to address.",
    5: "This issue highlights gender-based disparities and the need for women's empowerment programs that SDG 5 champions.",
    6: "Clean water and sanitation challenges directly impact community health and dignity, which SDG 6 strives to ensure for all.",
    7: "Unreliable energy access disrupts livelihoods and daily life, making SDG 7's goal of affordable and clean energy critically relevant.",
    8: "Lack of employment and economic opportunities drives migration and poverty, issues at the heart of SDG 8's focus on decent work.",
    9: "Infrastructure gaps isolate communities from services and markets, directly relating to SDG 9's focus on resilient infrastructure.",
    10: "Unequal access to resources and opportunities perpetuates social disparities that SDG 10 seeks to reduce.",
    11: "Inadequate community infrastructure and civic amenities affect settlement livability, which SDG 11 aims to improve.",
    12: "Unsustainable waste and consumption practices harm the environment and health, issues SDG 12 addresses through responsible production.",
    13: "Climate vulnerability and environmental challenges require the urgent action that SDG 13 calls for.",
    14: "Marine and water resource challenges affect livelihoods and ecosystems, central to SDG 14's conservation goals.",
    15: "Threats to land ecosystems, crops, and biodiversity relate directly to SDG 15's focus on protecting terrestrial life.",
    16: "Institutional failures and governance gaps undermine community welfare, which SDG 16 seeks to strengthen.",
    17: "Complex development challenges require the multi-stakeholder partnerships that SDG 17 promotes.",
}


class LLMExplainer:
    """
    Generates SDG classification explanations using a local LLM.
    Uses Ollama (qwen2.5:1.5b) when available, with template fallback.
    """
    
    def __init__(self, use_llm: bool = True):
        """
        Initialize and check if Ollama is available.
        
        Args:
            use_llm: Whether to attempt using the LLM (set False for --no-llm mode)
        """
        self.use_llm = use_llm and _check_ollama_available()
        
        if self.use_llm:
            print(f"  ✓ Local LLM connected: {OLLAMA_MODEL} via Ollama")
        elif use_llm:
            print(f"  ⚠ Ollama not available, using template-based explanations")
            print(f"    To enable: start Ollama server and pull {OLLAMA_MODEL}")
        else:
            print(f"  ℹ Using template-based explanations (--no-llm mode)")
    
    def explain(self, problem_text: str, sdg_num: int, sdg_name: str) -> str:
        """Generate explanation for a single problem-SDG mapping."""
        if self.use_llm:
            sdg_desc = SDG_DEFINITIONS[sdg_num]["description"]
            prompt = _build_prompt(problem_text, sdg_num, sdg_name, sdg_desc)
            response = _call_ollama(prompt, max_tokens=80)
            
            if response:
                response = response.strip()
                response = re.sub(r'^(answer|explanation|response|reason):\s*',
                                  '', response, flags=re.IGNORECASE)
                return response
        
        # Fallback
        return _FALLBACK_TEMPLATES.get(
            sdg_num,
            f"This problem relates to SDG {sdg_num} ({sdg_name})."
        )
    
    def explain_all(self, tasks: List[Dict]) -> List[str]:
        """
        Generate explanations for all tasks using parallel threading.
        
        Shows a progress bar so the user knows it's working.
        
        Args:
            tasks: List of dicts with 'problem_text', 'sdg_num', 'sdg_name'
        
        Returns:
            List of explanation strings (same order as input)
        """
        total = len(tasks)
        results = [""] * total
        
        if not self.use_llm:
            # Template mode: instant
            for i, task in enumerate(tasks):
                results[i] = _FALLBACK_TEMPLATES.get(
                    task["sdg_num"],
                    f"This problem relates to SDG {task['sdg_num']}."
                )
            return results
        
        # LLM mode: parallel with progress
        print(f"  Generating {total} LLM explanations ({MAX_WORKERS} parallel)...")
        completed = 0
        
        def _process(idx_task):
            idx, task = idx_task
            return idx, self.explain(
                task["problem_text"], task["sdg_num"], task["sdg_name"]
            )
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {
                executor.submit(_process, (i, t)): i
                for i, t in enumerate(tasks)
            }
            
            for future in as_completed(futures):
                idx, explanation = future.result()
                results[idx] = explanation
                completed += 1
                
                # Progress bar
                pct = completed / total * 100
                bar_len = 30
                filled = int(bar_len * completed / total)
                bar = "█" * filled + "░" * (bar_len - filled)
                sys.stdout.write(
                    f"\r  Progress: [{bar}] {completed}/{total} ({pct:.0f}%)"
                )
                sys.stdout.flush()
        
        print()  # newline after progress bar
        return results


# ── Public API ───────────────────────────────────────────────────────────────

_explainer_instance = None


def get_explainer(use_llm: bool = True) -> LLMExplainer:
    """Get or create the singleton LLM explainer instance."""
    global _explainer_instance
    if _explainer_instance is None:
        _explainer_instance = LLMExplainer(use_llm=use_llm)
    return _explainer_instance


def generate_explanation(problem_text: str, sdg_result: Dict) -> str:
    """Generate explanation for a single SDG classification."""
    explainer = get_explainer()
    return explainer.explain(
        problem_text, sdg_result["sdg_number"], sdg_result["sdg_name"],
    )


def generate_detailed_explanation(problem_text: str, sdg_result: Dict) -> Dict:
    """Generate detailed explanation with structured components."""
    sdg_num = sdg_result["sdg_number"]
    sdg_def = SDG_DEFINITIONS[sdg_num]
    
    return {
        "summary": generate_explanation(problem_text, sdg_result),
        "sdg_goal": sdg_def["description"],
        "evidence_keywords": sdg_result.get("matched_keywords", []),
        "confidence_level": _confidence_label(sdg_result.get("confidence", 0)),
        "generated_by": "Local LLM (qwen2.5:1.5b)" if get_explainer().use_llm else "Template",
    }


def explain_classifications(problem_text: str, classifications: List[Dict],
                             use_llm: bool = True) -> List[Dict]:
    """
    Add explanations to all SDG classifications for a problem.
    This is called per-problem. For batch processing, use explain_all_records().
    """
    for cls in classifications:
        cls["reason"] = generate_explanation(problem_text, cls)
        cls["detailed_explanation"] = generate_detailed_explanation(problem_text, cls)
    return classifications


def explain_all_records(records: List[Dict], use_llm: bool = True) -> List[Dict]:
    """
    Batch-generate explanations for ALL records at once using parallel threads.
    
    This is the fast path — collects all (problem, SDG) pairs first,
    then generates all explanations in parallel.
    
    Args:
        records: List of record dicts with 'gap_analysis' and 'classifications'
        use_llm: Whether to use LLM
    
    Returns:
        Records with explanations added to classifications
    """
    explainer = get_explainer(use_llm=use_llm)
    
    # Collect all (problem, SDG) pairs
    tasks = []
    task_map = []  # (record_idx, classification_idx)
    
    for rec_idx, record in enumerate(records):
        for cls_idx, cls in enumerate(record.get("classifications", [])):
            tasks.append({
                "problem_text": record["gap_analysis"],
                "sdg_num": cls["sdg_number"],
                "sdg_name": cls["sdg_name"],
            })
            task_map.append((rec_idx, cls_idx))
    
    # Generate all explanations in parallel
    explanations = explainer.explain_all(tasks)
    
    # Map explanations back to records
    for i, (rec_idx, cls_idx) in enumerate(task_map):
        cls = records[rec_idx]["classifications"][cls_idx]
        cls["reason"] = explanations[i]
        cls["detailed_explanation"] = {
            "summary": explanations[i],
            "sdg_goal": SDG_DEFINITIONS[cls["sdg_number"]]["description"],
            "evidence_keywords": cls.get("matched_keywords", []),
            "confidence_level": _confidence_label(cls.get("confidence", 0)),
            "generated_by": "Local LLM (qwen2.5:1.5b)" if explainer.use_llm else "Template",
        }
    
    print(f"  ✓ Generated {len(tasks)} explanations for {len(records)} problems")
    return records


def _confidence_label(confidence: float) -> str:
    if confidence >= 0.7: return "High"
    elif confidence >= 0.5: return "Medium"
    elif confidence >= 0.3: return "Low"
    else: return "Very Low"
