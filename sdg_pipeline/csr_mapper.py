"""
RAG-based CSR Mapper — Retrieves relevant companies using semantic search.

Instead of hardcoded SDG→company mappings, this module:
1. Embeds all CSR company descriptions into a vector store
2. For each classified problem, retrieves the most relevant companies
   using semantic similarity between problem text and CSR descriptions
3. Returns real companies with actual CSR activities that match the problem

This is a RAG (Retrieval Augmented Generation) approach where the
CSR knowledge base serves as the document store.
"""

import numpy as np
from typing import List, Dict, Optional
from .csr_knowledge_base import CSR_KNOWLEDGE_BASE


class CSRRetriever:
    """
    RAG-based CSR company retriever.
    
    Uses sentence embeddings to semantically match problems
    to companies based on their CSR descriptions.
    """
    
    def __init__(self, model=None):
        """
        Initialize the CSR Retriever.
        
        Args:
            model: A sentence transformer model instance (shared with classifier)
        """
        self.model = model
        self.knowledge_base = CSR_KNOWLEDGE_BASE
        self.csr_embeddings = None
        self.csr_texts = []
        
        if self.model is not None:
            self._build_index()
    
    def _build_index(self):
        """
        Build the vector index by embedding all CSR descriptions.
        
        Each company's CSR description + activities are combined into
        a single text, embedded, and stored for similarity search.
        """
        self.csr_texts = []
        raw_texts = []
        
        for entry in self.knowledge_base:
            # Combine CSR description with activities for richer embedding
            activities_str = ", ".join(entry.get("activities", []))
            combined = (
                f"{entry['company']} — {entry['sector']}. "
                f"{entry['csr_description']} "
                f"Key activities: {activities_str}."
            )
            raw_texts.append(combined)
            self.csr_texts.append(combined)
        
        # Batch-embed all CSR descriptions
        self.csr_embeddings = self.model.encode(
            raw_texts,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        
        print(f"  ✓ CSR RAG index built: {len(self.knowledge_base)} companies indexed")
    
    def retrieve(self, problem_text: str, sdg_numbers: List[int],
                 top_k: int = 5, sdg_boost: float = 0.30) -> Dict:
        """
        Retrieve relevant CSR companies for a problem using semantic search.
        
        The retrieval uses two signals:
        1. Semantic similarity between problem text and CSR descriptions
        2. SDG alignment boost — companies focusing on the same SDGs get a bonus
        
        Args:
            problem_text: The problem statement text
            sdg_numbers: List of classified SDG numbers for this problem
            top_k: Number of top companies to return
            sdg_boost: Score boost for SDG-aligned companies
        
        Returns:
            Dict with matched companies, their CSR details, and relevance scores
        """
        if self.model is None or self.csr_embeddings is None:
            # Fallback to SDG-based filtering if no model
            return self._fallback_retrieve(sdg_numbers, top_k)
        
        # Embed the problem text
        problem_embedding = self.model.encode(
            [problem_text], normalize_embeddings=True
        )[0]
        
        # Compute cosine similarity with all CSR descriptions
        similarities = np.dot(self.csr_embeddings, problem_embedding)
        
        # Apply SDG alignment boost (stronger weighting for SDG match)
        boosted_scores = []
        for idx, entry in enumerate(self.knowledge_base):
            base_score = float(similarities[idx])
            
            # Boost score if company's SDG focus overlaps with problem's SDGs
            sdg_overlap = set(entry.get("sdg_focus", [])) & set(sdg_numbers)
            
            if sdg_overlap:
                # Strong boost for SDG-aligned companies (0.30 per overlapping SDG)
                boost = sdg_boost * len(sdg_overlap)
            else:
                # Penalize companies with no SDG alignment (they're likely irrelevant)
                boost = -0.10
            
            boosted_scores.append({
                "index": idx,
                "base_similarity": round(base_score, 4),
                "sdg_boost": round(boost, 4),
                "final_score": round(base_score + boost, 4),
                "sdg_overlap": list(sdg_overlap),
            })
        
        # Sort by final score descending
        boosted_scores.sort(key=lambda x: x["final_score"], reverse=True)
        
        # Take top_k results
        top_results = boosted_scores[:top_k]
        
        # Build structured output
        matched_companies = []
        all_company_types = []
        all_actions = []
        
        for result in top_results:
            entry = self.knowledge_base[result["index"]]
            
            company_info = {
                "company": entry["company"],
                "sector": entry["sector"],
                "relevance_score": result["final_score"],
                "why_relevant": self._generate_match_reason(
                    problem_text, entry, result["sdg_overlap"]
                ),
                "csr_focus": entry["csr_description"][:200] + "...",
                "key_activities": entry.get("activities", []),
                "geography": entry.get("geography", []),
                "budget_range": entry.get("budget_range", "N/A"),
                "sdg_alignment": [f"SDG {s}" for s in entry.get("sdg_focus", [])],
            }
            matched_companies.append(company_info)
            
            # Aggregate unique company names and activities
            company_label = f"{entry['company']} ({entry['sector']})"
            if company_label not in all_company_types:
                all_company_types.append(company_label)
            
            # Only include activities from SDG-aligned companies
            if result.get("sdg_overlap"):
                for activity in entry.get("activities", []):
                    if activity not in all_actions:
                        all_actions.append(activity)
        
        # Supplement with SDG-specific recommended actions from config
        from .config import CSR_MAPPING
        for sdg_num in sdg_numbers:
            if sdg_num in CSR_MAPPING:
                for action in CSR_MAPPING[sdg_num].get("recommended_actions", []):
                    if action not in all_actions:
                        all_actions.append(action)
        
        return {
            "csr_company_types": all_company_types[:top_k],
            "recommended_actions": all_actions[:8],
            "matched_companies": matched_companies,
            "retrieval_method": "RAG (Semantic Search + SDG Boost)",
        }
    
    def _generate_match_reason(self, problem_text: str, csr_entry: Dict,
                                sdg_overlap: List[int]) -> str:
        """
        Generate a human-readable reason for why a company matches the problem.
        """
        company = csr_entry["company"]
        sector = csr_entry["sector"]
        activities = csr_entry.get("activities", [])
        
        # Pick the most relevant activities (first 2-3)
        relevant_activities = ", ".join(activities[:3])
        
        if sdg_overlap:
            sdg_labels = ", ".join(f"SDG {s}" for s in sdg_overlap)
            reason = (
                f"{company} ({sector}) is a strong match because their CSR programs "
                f"directly focus on {sdg_labels} through activities like {relevant_activities}."
            )
        else:
            reason = (
                f"{company} ({sector}) has relevant CSR programs including "
                f"{relevant_activities} that address similar community challenges."
            )
        
        return reason
    
    def _fallback_retrieve(self, sdg_numbers: List[int], top_k: int) -> Dict:
        """
        Fallback retrieval using SDG number matching when embeddings are unavailable.
        """
        matched = []
        for entry in self.knowledge_base:
            overlap = set(entry.get("sdg_focus", [])) & set(sdg_numbers)
            if overlap:
                matched.append((entry, len(overlap)))
        
        # Sort by overlap count
        matched.sort(key=lambda x: -x[1])
        top = matched[:top_k]
        
        companies = []
        actions = []
        matched_companies = []
        
        for entry, _ in top:
            label = f"{entry['company']} ({entry['sector']})"
            if label not in companies:
                companies.append(label)
            for act in entry.get("activities", []):
                if act not in actions:
                    actions.append(act)
            matched_companies.append({
                "company": entry["company"],
                "sector": entry["sector"],
                "relevance_score": 0.5,
                "why_relevant": f"{entry['company']} focuses on SDGs that align with this problem.",
                "csr_focus": entry["csr_description"][:200] + "...",
                "key_activities": entry.get("activities", []),
                "geography": entry.get("geography", []),
                "budget_range": entry.get("budget_range", "N/A"),
                "sdg_alignment": [f"SDG {s}" for s in entry.get("sdg_focus", [])],
            })
        
        return {
            "csr_company_types": companies[:top_k],
            "recommended_actions": actions[:8],
            "matched_companies": matched_companies,
            "retrieval_method": "SDG Matching (Fallback)",
        }


def map_csr(classifications: List[Dict], problem_text: str = "",
            retriever: Optional[CSRRetriever] = None) -> Dict:
    """
    Map SDG classifications to CSR recommendations using RAG.
    
    Args:
        classifications: List of SDG classification dicts
        problem_text: The problem statement text for semantic search
        retriever: CSRRetriever instance (if None, uses fallback)
    
    Returns:
        Dict with matched companies and recommended actions
    """
    sdg_numbers = [c["sdg_number"] for c in classifications]
    
    if retriever is not None:
        return retriever.retrieve(problem_text, sdg_numbers)
    
    # Fallback if no retriever
    fallback = CSRRetriever(model=None)
    return fallback._fallback_retrieve(sdg_numbers, top_k=5)


def get_capex_revex(classifications: List[Dict], problem_text: str) -> str:
    """
    Determine if the intervention is Capex or Revex based on the problem.
    
    Capex = Capital expenditure (one-time construction, equipment purchase)
    Revex = Revenue/recurring expenditure (services, training, operational)
    """
    text_lower = problem_text.lower()
    
    capex_indicators = [
        "build", "construct", "install", "machine", "equipment",
        "infrastructure", "road", "hospital", "school", "boundary",
        "wall", "fence", "borewell", "handpump", "hand pump",
        "water tank", "cremation ground", "library", "building",
        "ct scan", "mri", "nebuliser", "compound", "drainage",
    ]
    
    revex_indicators = [
        "training", "awareness", "service", "staff", "doctor",
        "nurse", "teacher", "campaign", "scheme", "programme",
        "program", "ambulance service", "bus service", "transport",
        "information", "daily", "regular", "maintain", "operate",
    ]
    
    has_capex = any(kw in text_lower for kw in capex_indicators)
    has_revex = any(kw in text_lower for kw in revex_indicators)
    
    if has_capex and has_revex:
        return "Capex + Revex"
    elif has_capex:
        return "Capex"
    elif has_revex:
        return "Revex"
    else:
        sdg_nums = [c["sdg_number"] for c in classifications]
        capex_sdgs = {6, 7, 9, 11}
        if any(s in capex_sdgs for s in sdg_nums):
            return "Capex"
        return "Revex"
