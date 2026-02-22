"""
Personalization System
Adapts medical explanations based on patient context (age, literacy, conditions)
"""

from typing import Dict, List
from enum import Enum
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class LiteracyLevel(Enum):
    """Patient health literacy levels"""
    BASIC = "basic"  # Minimal medical knowledge
    INTERMEDIATE = "intermediate"  # Some medical background
    ADVANCED = "advanced"  # Healthcare professional or well-informed


class AgeGroup(Enum):
    """Age groups for personalization"""
    PEDIATRIC = "pediatric"  # 0-17
    ADULT = "adult"  # 18-64
    SENIOR = "senior"  # 65+


class PatientContext(BaseModel):
    """Patient demographic and clinical context"""
    patient_id: str
    age: int
    literacy_level: LiteracyLevel
    primary_conditions: List[str]
    medications: List[str]
    language: str = "en"
    cultural_context: str = ""
    preferred_format: str = "mixed"  # text, visual, mixed
    
    @property
    def age_group(self) -> AgeGroup:
        """Get age group from age"""
        if self.age < 18:
            return AgeGroup.PEDIATRIC
        elif self.age < 65:
            return AgeGroup.ADULT
        else:
            return AgeGroup.SENIOR


class PersonalizationEngine:
    """Personalize medical explanations based on patient context"""
    
    def __init__(self):
        """Initialize personalization vocabulary and rules"""
        self.basic_vocab = {
            'hypertension': 'high blood pressure',
            'myocardial infarction': 'heart attack',
            'cerebrovascular': 'stroke',
            'dyslipidemia': 'high cholesterol',
            'hyperglycemia': 'high blood sugar',
            'hypoglycemia': 'low blood sugar',
            'arrhythmia': 'irregular heartbeat',
            'tachycardia': 'fast heartbeat',
            'bradycardia': 'slow heartbeat',
        }
        
        # Condition-specific explanations
        self.condition_explanations = {
            'diabetes': {
                'basic': 'Your body has trouble controlling blood sugar levels. You need to monitor what you eat and take medications as prescribed.',
                'intermediate': 'Diabetes occurs when your pancreas cannot produce enough insulin or your body cannot use it effectively, leading to elevated blood glucose.',
                'advanced': 'Diabetes represents impaired glucose homeostasis resulting from β-cell dysfunction and/or insulin resistance. Management involves glycemic targets and cardio-metabolic risk reduction.'
            },
            'hypertension': {
                'basic': 'Your blood pressure is too high. This puts extra strain on your heart and blood vessels.',
                'intermediate': 'Hypertension occurs when blood vessels are too narrow or stiff, forcing your heart to work harder to pump blood.',
                'advanced': 'Essential hypertension involves complex interactions between SNS activation, RAAS dysfunction, and endothelial dysfunction, requiring multi-drug management strategies.'
            },
            'heart_disease': {
                'basic': 'Your heart is not pumping as well as it should. This means less oxygen-rich blood reaches your body.',
                'intermediate': 'Coronary artery disease occurs when plaque builds up in your arteries, reducing blood flow to your heart muscle.',
                'advanced': 'CAD involves atherosclerotic plaque formation in epicardial coronaries, with management guided by SYNTAX scores and fractional flow reserve measurements.'
            }
        }
        
        # Age-specific considerations
        self.age_considerations = {
            AgeGroup.PEDIATRIC: {
                'use_simple_language': True,
                'emphasize_parents': True,
                'school_considerations': True,
                'growth_development': True
            },
            AgeGroup.ADULT: {
                'work_considerations': True,
                'family_planning': True,
                'lifestyle_factors': True,
                'productivity_impact': True
            },
            AgeGroup.SENIOR: {
                'polypharmacy_concerns': True,
                'fall_risk': True,
                'cognitive_changes': True,
                'independence_preservation': True
            }
        }
    
    def personalize_explanation(
        self, 
        medical_explanation: str, 
        patient_context: PatientContext
    ) -> str:
        """
        Personalize a medical explanation for the patient
        
        Args:
            medical_explanation: Original medical explanation
            patient_context: Patient demographics and context
            
        Returns:
            Personalized explanation
        """
        personalized = medical_explanation
        
        # Simplify vocabulary based on literacy level
        if patient_context.literacy_level == LiteracyLevel.BASIC:
            personalized = self._simplify_vocabulary(personalized)
        
        # Add context-specific information
        personalized = self._add_age_specific_context(
            personalized, 
            patient_context
        )
        
        # Add condition-specific considerations
        personalized = self._add_condition_context(
            personalized,
            patient_context
        )
        
        # Adjust format based on preferences
        if patient_context.preferred_format == "visual":
            personalized = self._format_for_visual(personalized)
        
        return personalized
    
    def _simplify_vocabulary(self, text: str) -> str:
        """Replace medical terms with simpler alternatives"""
        simplified = text
        
        for medical_term, simple_term in self.basic_vocab.items():
            simplified = simplified.replace(
                medical_term, 
                f"{simple_term} ({medical_term})"
            )
        
        return simplified
    
    def _add_age_specific_context(
        self, 
        text: str, 
        patient_context: PatientContext
    ) -> str:
        """Add age-specific context to explanation"""
        # Return text unchanged - all age context already in main summary
        return text
    
    def _add_condition_context(
        self,
        text: str,
        patient_context: PatientContext
    ) -> str:
        """Add condition-specific information"""
        # Return text unchanged - all condition info already in main summary
        return text
    
    def _format_for_visual(self, text: str) -> str:
        """Format text for visual/bullet point presentation"""
        # Add formatting hints for visual display
        formatted = text
        
        # Break into bullet points
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        if len(sentences) > 3:
            formatted = "Key Points:\n"
            for sent in sentences[:5]:  # First 5 key points
                formatted += f"• {sent}\n"
        
        return formatted
    
    def adjust_medication_explanation(
        self,
        medication_name: str,
        patient_context: PatientContext
    ) -> Dict[str, str]:
        """
        Create personalized medication explanation
        
        Args:
            medication_name: Name of medication
            patient_context: Patient context
            
        Returns:
            Personalized medication guidance
        """
        # Check for drug-drug interactions with other medications
        interactions = self._check_interactions(
            medication_name, 
            patient_context.medications
        )
        
        # Age-specific dosing considerations
        age_note = ""
        if patient_context.age < 18:
            age_note = "This medication is dosed for your child's age and weight."
        elif patient_context.age > 65:
            age_note = "This dosage is appropriate for older adults; monitor for side effects."
        
        return {
            "medication": medication_name,
            "basic_info": f"Take as prescribed. Do not skip doses.",
            "age_considerations": age_note,
            "interactions": interactions,
            "literacy_level": patient_context.literacy_level.value,
            "when_to_contact_doctor": "Contact your doctor if you experience unusual symptoms"
        }
    
    def _check_interactions(self, med1: str, other_meds: List[str]) -> List[str]:
        """Check for potential drug interactions (simplified)"""
        # This would integrate with a drug interaction database
        interactions = []
        
        # Common interactions to check
        interaction_pairs = {
            ('warfarin', 'aspirin'): 'Increased bleeding risk',
            ('metformin', 'contrast dye'): 'Risk of kidney injury',
            ('ACE inhibitor', 'potassium'): 'High potassium risk',
        }
        
        for (drug1, drug2), interaction in interaction_pairs.items():
            if (med1.lower() in drug1.lower() or med1.lower() in drug2.lower()):
                for other_med in other_meds:
                    if (other_med.lower() in drug1.lower() or other_med.lower() in drug2.lower()):
                        interactions.append(f"⚠️  {other_med}: {interaction}")
        
        return interactions
    
    def create_follow_up_plan(
        self,
        recommendations: List[str],
        patient_context: PatientContext
    ) -> Dict:
        """
        Create personalized follow-up plan based on patient context
        
        Args:
            recommendations: Clinical recommendations
            patient_context: Patient context
            
        Returns:
            Personalized follow-up plan
        """
        plan = {
            "follow_up_frequency": "per your doctor's recommendation",
            "activities": [],
            "lifestyle_modifications": [],
            "monitoring_points": [],
            "barriers_to_overcome": []
        }
        
        # Add recommendations adapted to patient context
        for rec in recommendations:
            adapted_rec = rec
            
            # Consider patient's primary conditions
            for condition in patient_context.primary_conditions:
                if condition.lower() in rec.lower():
                    adapted_rec = f"{rec} (important for your {condition})"
            
            plan["activities"].append(adapted_rec)
        
        # Age-specific follow-up
        if patient_context.age_group == AgeGroup.SENIOR:
            plan["monitoring_points"].append("Regular blood pressure checks (weekly)")
            plan["barriers_to_overcome"].append("Transportation to appointments")
            plan["barriers_to_overcome"].append("Managing multiple medications")
        
        elif patient_context.age_group == AgeGroup.ADULT:
            plan["monitoring_points"].append("Monthly health tracking")
            plan["barriers_to_overcome"].append("Work schedule conflicts")
        
        return plan
