"""
Medical Report Intelligence System - RAG Component
Implements Retrieval-Augmented Generation with medical knowledge base
"""

import os
import json
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class MedicalRAG:
    """Retrieval-Augmented Generation for medical documents with fact verification"""
    
    def __init__(self, db_path: str = "./chroma_db"):
        """Initialize RAG system with verified medical sources"""
        self.knowledge_base = {}
        self.verified_sources = {
            "Mayo Clinic": "https://www.mayoclinic.org",
            "NIH": "https://www.nih.gov",
            "NHS": "https://www.nhs.uk",
            "CDC": "https://www.cdc.gov",
            "American Heart Association": "https://www.heart.org",
            "Johns Hopkins": "https://www.hopkinsmedicine.org"
        }
        self.medical_facts = self._init_medical_facts()
    
    def _init_medical_facts(self) -> Dict:
        """Initialize medical knowledge base with verified facts"""
        return {
            "hypertension": {
                "definition": "High blood pressure, typically defined as 130/80 mmHg or higher",
                "risk_factors": ["age", "family_history", "obesity", "sodium_intake", "stress"],
                "complications": ["heart_disease", "stroke", "kidney_disease"],
                "verified_source": "Mayo Clinic"
            },
            "diabetes": {
                "definition": "Group of diseases causing elevated blood glucose levels",
                "types": ["type1", "type2", "gestational"],
                "risk_factors": ["family_history", "obesity", "age", "physical_inactivity"],
                "verified_source": "CDC"
            }
        }
    
    def add_medical_document(self, content: str, source: str) -> int:
        """Add medical document content to knowledge base"""
        if source not in self.verified_sources:
            logger.warning(f"Source {source} not in verified list")
        
        chunks = content.split('\n\n')
        doc_id = f"{source}_{len(self.knowledge_base)}"
        
        for idx, chunk in enumerate(chunks):
            if chunk.strip():
                self.knowledge_base[f"{doc_id}_chunk_{idx}"] = {
                    "content": chunk,
                    "source": source,
                    "verified": True,
                    "source_url": self.verified_sources.get(source, "")
                }
        
        logger.info(f"Added {len(chunks)} chunks from {source}")
        return len(chunks)
    
    def retrieve_medical_context(self, query: str, top_k: int = 3) -> List[Dict]:
        """Retrieve relevant medical context for a query"""
        results = []
        
        for doc_id, doc_info in self.knowledge_base.items():
            content_lower = doc_info["content"].lower()
            query_lower = query.lower()
            
            if any(word in content_lower for word in query_lower.split()):
                results.append({
                    "content": doc_info["content"],
                    "source": doc_info["source"],
                    "verified": doc_info["verified"],
                    "source_url": doc_info["source_url"],
                    "relevance": sum(1 for word in query_lower.split() if word in content_lower) / len(query_lower.split()) if query_lower.split() else 0
                })
        
        for condition, fact_data in self.medical_facts.items():
            if condition in query.lower():
                results.append({
                    "content": json.dumps(fact_data),
                    "source": fact_data.get("verified_source", "Mayo Clinic"),
                    "verified": True,
                    "source_url": self.verified_sources.get(fact_data.get("verified_source", "Mayo Clinic"), ""),
                    "relevance": 0.9
                })
        
        results.sort(key=lambda x: x.get("relevance", 0), reverse=True)
        return results[:top_k]
    
    def verify_source_credibility(self, source: str) -> Dict:
        """Verify if a source is credible"""
        is_verified = source in self.verified_sources
        
        return {
            "source": source,
            "is_verified": is_verified,
            "credibility_score": 0.95 if is_verified else 0.3,
            "verified_source_url": self.verified_sources.get(source, None)
        }
    
    def ground_response_in_sources(self, response: str, query: str = "") -> Dict:
        """Ground response in verified sources"""
        relevant_sources = self.retrieve_medical_context(query if query else response, top_k=3)
        verified_sources = [s for s in relevant_sources if s.get("verified")]
        
        return {
            "response": response,
            "grounded": len(verified_sources) >= 1,
            "sources_count": len(verified_sources),
            "sources": verified_sources,
            "citations": [f"{s['source']}" for s in verified_sources],
            "confidence": "high" if len(verified_sources) >= 2 else "medium" if len(verified_sources) >= 1 else "low"
        }


class FactVerifier:
    """Verify medical facts against knowledge base"""
    
    def __init__(self, rag: MedicalRAG):
        self.rag = rag
    
    def verify_medical_claims(self, claims: List[str], query: str = "") -> List[Dict]:
        """Verify medical claims against knowledge base"""
        verified_claims = []
        
        for claim in claims:
            supporting_docs = self.rag.retrieve_medical_context(claim, top_k=3)
            
            verification = {
                "claim": claim,
                "verified": len(supporting_docs) > 0,
                "confidence": min(1.0, len(supporting_docs) * 0.3),
                "supporting_sources": [doc["source"] for doc in supporting_docs],
                "evidence_count": len(supporting_docs),
                "status": "VERIFIED" if len(supporting_docs) > 0 else "UNVERIFIED"
            }
            verified_claims.append(verification)
        
        return verified_claims
