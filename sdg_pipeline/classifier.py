"""
SDG Classifier Module — Hybrid keyword + embedding classification.

Uses a two-pronged approach:
1. Keyword matching: Fast, high-precision for obvious cases
2. Sentence embeddings: Semantic similarity for nuanced problems

Final score = weighted combination of both approaches.
"""

import numpy as np
from typing import List, Dict, Tuple, Optional
from .config import (
    SDG_DEFINITIONS, EMBEDDING_MODEL_NAME,
    KEYWORD_WEIGHT, EMBEDDING_WEIGHT,
    CONFIDENCE_THRESHOLD, MAX_SDGS_PER_PROBLEM,
)


class SDGClassifier:
    """Multi-label SDG classifier using keyword + embedding hybrid approach."""
    
    def __init__(self, use_embeddings: bool = True):
        """
        Initialize the classifier.
        
        Args:
            use_embeddings: Whether to use sentence embeddings (requires sentence-transformers)
        """
        self.use_embeddings = use_embeddings
        self.model = None
        self.sdg_embeddings = None
        
        if use_embeddings:
            self._load_embedding_model()
    
    def _load_embedding_model(self):
        """Load sentence transformer model and pre-compute SDG embeddings."""
        try:
            from sentence_transformers import SentenceTransformer
            
            print(f"  Loading embedding model: {EMBEDDING_MODEL_NAME}...")
            self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)
            
            # Pre-compute embeddings for all SDG anchor texts
            self.sdg_embeddings = {}
            for sdg_num, sdg_def in SDG_DEFINITIONS.items():
                # Combine description and anchor texts
                texts = [sdg_def["description"]] + sdg_def["anchor_texts"]
                embeddings = self.model.encode(texts, normalize_embeddings=True)
                # Store mean embedding as the SDG representation
                self.sdg_embeddings[sdg_num] = np.mean(embeddings, axis=0)
            
            print(f"  ✓ Model loaded and {len(self.sdg_embeddings)} SDG embeddings computed")
            
        except ImportError:
            print("  ⚠ sentence-transformers not available, falling back to keyword-only mode")
            self.use_embeddings = False
    
    def _keyword_score(self, text: str, sdg_num: int) -> float:
        """
        Compute keyword match score for a text against an SDG.
        
        Args:
            text: Preprocessed problem text (lowercase)
            sdg_num: SDG number (1-17)
        
        Returns:
            Normalized keyword score in [0, 1]
        """
        keywords = SDG_DEFINITIONS[sdg_num]["keywords"]
        text_lower = text.lower()
        
        matches = 0
        matched_keywords = []
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matches += 1
                matched_keywords.append(keyword)
        
        # Normalize: more matches = higher score, capped at 1.0
        # Use log-ish scaling so 1 match gives ~0.3, 3+ matches gives ~0.8+
        if matches == 0:
            score = 0.0
        elif matches == 1:
            score = 0.35
        elif matches == 2:
            score = 0.55
        elif matches == 3:
            score = 0.75
        else:
            score = min(1.0, 0.75 + 0.05 * (matches - 3))
        
        return score, matched_keywords
    
    def _embedding_score(self, text: str, sdg_num: int) -> float:
        """
        Compute embedding cosine similarity between text and SDG.
        
        Args:
            text: Problem text
            sdg_num: SDG number
        
        Returns:
            Cosine similarity score in [0, 1]
        """
        if not self.use_embeddings or self.model is None:
            return 0.0
        
        text_embedding = self.model.encode([text], normalize_embeddings=True)[0]
        sdg_embedding = self.sdg_embeddings[sdg_num]
        
        # Cosine similarity (already normalized)
        similarity = np.dot(text_embedding, sdg_embedding)
        
        # Clamp to [0, 1]
        return max(0.0, float(similarity))
    
    def classify(self, text: str, threshold: float = None, max_sdgs: int = None) -> List[Dict]:
        """
        Classify a problem text into SDGs.
        
        Args:
            text: Preprocessed problem text
            threshold: Minimum confidence score (default from config)
            max_sdgs: Maximum SDGs to assign (default from config)
        
        Returns:
            List of dicts with sdg_number, sdg_name, confidence, matched_keywords
        """
        if threshold is None:
            threshold = CONFIDENCE_THRESHOLD
        if max_sdgs is None:
            max_sdgs = MAX_SDGS_PER_PROBLEM
        
        scores = []
        
        for sdg_num in range(1, 18):
            kw_score, matched_kws = self._keyword_score(text, sdg_num)
            emb_score = self._embedding_score(text, sdg_num) if self.use_embeddings else 0.0
            
            if self.use_embeddings:
                combined = KEYWORD_WEIGHT * kw_score + EMBEDDING_WEIGHT * emb_score
            else:
                combined = kw_score
            
            scores.append({
                "sdg_number": sdg_num,
                "sdg_name": SDG_DEFINITIONS[sdg_num]["name"],
                "sdg_label": f"SDG {sdg_num}",
                "confidence": round(combined, 4),
                "keyword_score": round(kw_score, 4),
                "embedding_score": round(emb_score, 4),
                "matched_keywords": matched_kws,
            })
        
        # Sort by confidence descending
        scores.sort(key=lambda x: x["confidence"], reverse=True)
        
        # Filter by threshold and limit
        results = [s for s in scores if s["confidence"] >= threshold][:max_sdgs]
        
        # If nothing passes threshold, return top 1 with a note
        if not results and scores:
            top = scores[0]
            top["low_confidence"] = True
            results = [top]
        
        return results
    
    def classify_batch(self, texts: List[str], threshold: float = None,
                       max_sdgs: int = None) -> List[List[Dict]]:
        """
        Classify a batch of problem texts.
        
        For embedding approach, this pre-computes all text embeddings at once
        for efficiency.
        
        Args:
            texts: List of problem texts
            threshold: Minimum confidence score
            max_sdgs: Maximum SDGs per problem
        
        Returns:
            List of classification results per text
        """
        if threshold is None:
            threshold = CONFIDENCE_THRESHOLD
        if max_sdgs is None:
            max_sdgs = MAX_SDGS_PER_PROBLEM
        
        # Pre-compute all text embeddings at once for efficiency
        text_embeddings = None
        if self.use_embeddings and self.model is not None:
            print(f"  Computing embeddings for {len(texts)} texts...")
            text_embeddings = self.model.encode(texts, normalize_embeddings=True,
                                                  show_progress_bar=True,
                                                  batch_size=32)
        
        results = []
        for i, text in enumerate(texts):
            scores = []
            
            for sdg_num in range(1, 18):
                kw_score, matched_kws = self._keyword_score(text, sdg_num)
                
                # Use pre-computed embedding if available
                if text_embeddings is not None:
                    emb_score = float(max(0.0, np.dot(
                        text_embeddings[i], self.sdg_embeddings[sdg_num]
                    )))
                else:
                    emb_score = 0.0
                
                if self.use_embeddings:
                    combined = KEYWORD_WEIGHT * kw_score + EMBEDDING_WEIGHT * emb_score
                else:
                    combined = kw_score
                
                scores.append({
                    "sdg_number": sdg_num,
                    "sdg_name": SDG_DEFINITIONS[sdg_num]["name"],
                    "sdg_label": f"SDG {sdg_num}",
                    "confidence": round(combined, 4),
                    "keyword_score": round(kw_score, 4),
                    "embedding_score": round(emb_score, 4),
                    "matched_keywords": matched_kws,
                })
            
            scores.sort(key=lambda x: x["confidence"], reverse=True)
            
            # ── Post-scoring filters ──
            # Require keyword evidence for SDGs that are rarely relevant
            # in rural India surveys (SDG 14: marine, SDG 17: partnerships)
            KEYWORD_REQUIRED_SDGS = {14, 17}
            
            # For low-confidence matches (below 0.25), require at least 1 keyword hit
            # This prevents pure-embedding false positives like yoga→SDG14
            filtered = []
            for s in scores:
                if s["confidence"] < threshold:
                    continue
                
                # Block SDGs that need explicit keyword evidence
                if s["sdg_number"] in KEYWORD_REQUIRED_SDGS and s["keyword_score"] == 0:
                    continue
                
                # For any SDG with very low confidence, require keyword support
                if s["confidence"] < 0.25 and s["keyword_score"] == 0:
                    continue
                
                filtered.append(s)
            
            filtered = filtered[:max_sdgs]
            
            if not filtered and scores:
                top = scores[0]
                top["low_confidence"] = True
                filtered = [top]
            
            results.append(filtered)
        
        return results
