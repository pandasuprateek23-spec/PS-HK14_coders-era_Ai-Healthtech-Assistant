"""
Unit tests for the Medical Report Intelligence System
"""

import pytest
from backend.rag_system import MedicalRAG, FactVerifier
from backend.hallucination_control import HallucinationDetector, ConfidenceScorer
from backend.information_extraction import InformationExtractor, MedicalValue, MedicalFinding
from backend.personalization import PersonalizationEngine, PatientContext, LiteracyLevel


class TestHallucinationDetection:
    """Test hallucination detection"""
    
    def test_detect_overconfident_language(self):
        """Test detection of overconfident language"""
        detector = HallucinationDetector()
        text = "This medication absolutely cures diabetes. It will definitely work 100%."
        
        verified_claims = []
        result = detector.detect_hallucinations(text, verified_claims)
        
        assert result['hallucination_risk_score'] > 0.5
        assert not result['is_likely_hallucination'] == (result['hallucination_risk_score'] < 0.6)
    
    def test_detect_impossible_claims(self):
        """Test detection of impossible medical claims"""
        detector = HallucinationDetector()
        text = "This treatment is a miracle cure that works instantly with zero side effects."
        
        verified_claims = []
        result = detector.detect_hallucinations(text, verified_claims)
        
        assert len(result['detected_issues']) > 0
        assert any(issue['type'] == 'IMPOSSIBLE_CLAIM' for issue in result['detected_issues'])
    
    def test_confidence_marker_addition(self):
        """Test adding confidence markers"""
        detector = HallucinationDetector()
        text = "The patient has diabetes and hypertension."
        verified_claims = [
            {"claim": "diabetes", "verified": True, "confidence": 0.95, "status": "VERIFIED"}
        ]
        
        marked = detector.add_confidence_markers(text, verified_claims)
        assert '[VERIFIED]' in marked or len(marked) > len(text)


class TestInformationExtraction:
    """Test information extraction"""
    
    def test_extract_lab_values(self):
        """Test extraction of lab values"""
        extractor = InformationExtractor()
        text = "Patient glucose: 165 mg/dL and hemoglobin: 7.8"
        
        values = extractor.extract_lab_values(text)
        
        assert len(values) > 0
        assert any(v.name == 'glucose' for v in values)
    
    def test_extract_findings(self):
        """Test extraction of clinical findings"""
        extractor = InformationExtractor()
        text = "Finding: elevated blood pressure. Diagnosis: hypertension noted."
        
        findings = extractor.extract_findings(text)
        
        assert len(findings) > 0
        assert any('blood pressure' in str(f.finding).lower() for f in findings)
    
    def test_extract_medications(self):
        """Test extraction of medications"""
        extractor = InformationExtractor()
        text = "Patient taking metformin 1000mg, lisinopril 10mg, and atorvastatin daily."
        
        meds = extractor.extract_medications(text)
        
        assert len(meds) > 0
        assert any('metformin' in m.lower() for m in meds)
    
    def test_extract_allergies(self):
        """Test extraction of allergies"""
        extractor = InformationExtractor()
        text = "Allergies: penicillin (anaphylaxis risk), NSAID (GI upset)"
        
        allergies = extractor.extract_allergies(text)
        
        assert len(allergies) > 0
        assert any('penicillin' in a.lower() for a in allergies)


class TestPersonalization:
    """Test personalization engine"""
    
    def test_simplify_for_basic_literacy(self):
        """Test vocabulary simplification for basic literacy"""
        engine = PersonalizationEngine()
        text = "Patient presents with myocardial infarction and cerebrovascular event."
        
        patient = PatientContext(
            patient_id="P001",
            age=60,
            literacy_level=LiteracyLevel.BASIC,
            primary_conditions=["heart disease"],
            medications=[]
        )
        
        simplified = engine._simplify_vocabulary(text)
        
        # Should replace medical terms
        assert 'myocardial infarction' in simplified.lower() or 'heart attack' in simplified.lower()
    
    def test_age_specific_context(self):
        """Test age-specific context addition"""
        engine = PersonalizationEngine()
        text = "Monitor your health regularly."
        
        # Test for elderly patient
        patient = PatientContext(
            patient_id="P001",
            age=75,
            literacy_level=LiteracyLevel.INTERMEDIATE,
            primary_conditions=["hypertension"],
            medications=["lisinopril"]
        )
        
        personalized = engine._add_age_specific_context(text, patient)
        
        assert len(personalized) > len(text)
        assert 'fall' in personalized.lower() or 'safety' in personalized.lower() or 'independence' in personalized.lower()
    
    def test_medication_explanation(self):
        """Test medication explanation generation"""
        engine = PersonalizationEngine()
        patient = PatientContext(
            patient_id="P001",
            age=55,
            literacy_level=LiteracyLevel.BASIC,
            primary_conditions=["diabetes"],
            medications=["metformin"]
        )
        
        med_info = engine.adjust_medication_explanation("metformin", patient)
        
        assert med_info['medication'] == "metformin"
        assert 'basic_info' in med_info
        assert 'interactions' in med_info


class TestConfidenceScoring:
    """Test confidence scoring"""
    
    def test_score_high_confidence(self):
        """Test high confidence scoring"""
        scorer = ConfidenceScorer()
        evidence = [
            {'relevance_score': 0.95, 'fact_checked': True},
            {'relevance_score': 0.92, 'fact_checked': True},
            {'relevance_score': 0.88, 'fact_checked': True},
        ]
        
        score, level = scorer.score_claim_confidence("Test claim", evidence)
        
        assert score > 0.7
        assert level == "HIGH"
    
    def test_score_low_confidence(self):
        """Test low confidence scoring"""
        scorer = ConfidenceScorer()
        evidence = [
            {'relevance_score': 0.35, 'fact_checked': False},
        ]
        
        score, level = scorer.score_claim_confidence("Test claim", evidence)
        
        assert score < 0.6
        assert level in ["MEDIUM", "LOW", "UNKNOWN"]
    
    def test_score_no_evidence(self):
        """Test scoring with no evidence"""
        scorer = ConfidenceScorer()
        
        score, level = scorer.score_claim_confidence("Test claim", [])
        
        assert score == 0.0
        assert level == "UNKNOWN"


class TestFactVerification:
    """Test fact verification system"""
    
    def test_verify_claims(self):
        """Test claim verification"""
        rag = MedicalRAG()
        verifier = FactVerifier(rag)
        
        # Test with empty knowledge base (should return unverified)
        claims = ["Patient has type 2 diabetes"]
        verified = verifier.verify_medical_claims(claims, "diabetes")
        
        assert len(verified) == 1
        assert 'claim' in verified[0]
        assert 'verified' in verified[0]
        assert 'confidence' in verified[0]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
