"""
Hallucination Control System
Detects and prevents medical hallucinations in LLM outputs
"""

import re
from typing import List, Dict, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ConfidenceLevel(Enum):
    """Confidence levels for medical statements"""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class HallucinationDetector:
    """Detect potential hallucinations in medical text"""
    
    def __init__(self):
        """Initialize hallucination detection patterns and rules"""
        # Medical terms that require verified sources
        self.high_stakes_terms = [
            "cures", "guarantees", "100%", "proven", "definitely",
            "always works", "never fails", "miracle", "breakthrough"
        ]
        
        # Terms indicating uncertainty
        self.uncertainty_terms = [
            "may", "might", "possibly", "perhaps", "could", "suggests",
            "preliminary", "preliminary evidence", "some studies"
        ]
        
        # Impossible medical claims
        self.impossible_patterns = [
            r"instant cure",
            r"cure\s+(?:any|all)\s+\w+",
            r"side.?effect.?free",
            r"100%\s+effective",
        ]
    
    def detect_hallucinations(self, text: str, verified_claims: List[Dict]) -> Dict:
        """
        Detect potential hallucinations in medical text
        
        Args:
            text: Generated medical text to analyze
            verified_claims: List of verified medical claims
            
        Returns:
            Hallucination detection results
        """
        hallucination_score = 0.0
        detected_issues = []
        
        # Check for overly confident language
        for term in self.high_stakes_terms:
            if re.search(rf'\b{term}\b', text, re.IGNORECASE):
                detected_issues.append({
                    "type": "OVERCONFIDENT_LANGUAGE",
                    "term": term,
                    "severity": "HIGH",
                    "message": f"Overly confident language detected: '{term}'"
                })
                hallucination_score += 0.15
        
        # Check for impossible patterns
        for pattern in self.impossible_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                detected_issues.append({
                    "type": "IMPOSSIBLE_CLAIM",
                    "pattern": pattern,
                    "severity": "CRITICAL",
                    "message": "Detected impossible medical claim"
                })
                hallucination_score += 0.25
        
        # Check unverified claims
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        verified_count = 0
        unverified_count = 0
        
        for sentence in sentences:
            is_verified = any(
                claim["verified"] for claim in verified_claims
                if claim["claim"].lower() in sentence.lower()
            )
            if is_verified:
                verified_count += 1
            else:
                unverified_count += 1
        
        if unverified_count > verified_count:
            detected_issues.append({
                "type": "UNVERIFIED_CONTENT",
                "severity": "MEDIUM",
                "message": f"More unverified content ({unverified_count}) than verified ({verified_count})"
            })
            hallucination_score += 0.1
        
        # Cap hallucination score
        hallucination_score = min(1.0, hallucination_score)
        
        return {
            "hallucination_risk_score": hallucination_score,
            "is_likely_hallucination": hallucination_score > 0.6,
            "detected_issues": detected_issues,
            "issue_count": len(detected_issues),
            "recommendation": "REQUIRES_REVIEW" if hallucination_score > 0.5 else "SAFE_TO_USE"
        }
    
    def add_confidence_markers(self, text: str, verified_claims: List[Dict]) -> str:
        """
        Add confidence and uncertainty markers to text
        
        Args:
            text: Medical text to augment
            verified_claims: List of verified claims
            
        Returns:
            Text with added confidence markers
        """
        marked_text = text
        confidence_indicators = []
        
        sentences = [s.strip() for s in marked_text.split('.') if s.strip()]
        
        for sentence in sentences:
            for claim in verified_claims:
                if claim["claim"].lower() in sentence.lower():
                    confidence = claim["confidence"]
                    status = claim["status"]
                    
                    if confidence > 0.8:
                        marker = "[VERIFIED]"
                    elif confidence > 0.5:
                        marker = "[LIKELY_ACCURATE]"
                    else:
                        marker = "[UNVERIFIED]"
                    
                    # Replace sentence with marked version
                    if marker not in sentence:
                        marked_text = marked_text.replace(
                            sentence,
                            f"{sentence} {marker}"
                        )
        
        return marked_text


class ConfidenceScorer:
    """Score confidence levels for medical statements"""
    
    def score_claim_confidence(self, claim: str, supporting_evidence: List[Dict]) -> Tuple[float, str]:
        """
        Score confidence in a medical claim based on evidence
        
        Args:
            claim: Medical claim to score
            supporting_evidence: List of supporting evidence documents
            
        Returns:
            Tuple of (confidence_score, confidence_level)
        """
        if not supporting_evidence:
            return (0.0, ConfidenceLevel.UNKNOWN.value)
        
        # Calculate confidence based on quantity and quality of evidence
        avg_relevance = sum(e.get("relevance_score", 0) for e in supporting_evidence) / len(supporting_evidence)
        verified_count = sum(1 for e in supporting_evidence if e.get("fact_checked", False))
        
        confidence_score = (avg_relevance * 0.6) + ((verified_count / len(supporting_evidence)) * 0.4)
        
        if confidence_score > 0.8:
            level = ConfidenceLevel.HIGH.value
        elif confidence_score > 0.5:
            level = ConfidenceLevel.MEDIUM.value
        elif confidence_score > 0.2:
            level = ConfidenceLevel.LOW.value
        else:
            level = ConfidenceLevel.UNKNOWN.value
        
        return (confidence_score, level)
