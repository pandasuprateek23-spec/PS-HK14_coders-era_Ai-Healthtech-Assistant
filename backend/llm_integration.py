"""
LLM Integration and Response Generation
Handles communication with OpenAI GPT models for medical report generation
"""

from typing import Dict, List, Tuple, Optional
import os
from openai import OpenAI
import json
import logging

logger = logging.getLogger(__name__)


class MedicalReportGenerator:
    """Generate medical reports using LLM with safety guardrails"""
    
    def __init__(self, model: str = "gpt-4-turbo"):
        """
        Initialize LLM integration
        
        Args:
            model: OpenAI model to use
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "sk-test-placeholder-key":
            self.client = OpenAI(api_key=api_key)
            self.api_available = True
        else:
            self.client = None
            self.api_available = False
        
        self.model = model
        self.temperature = 0.3  # Lower temperature for medical accuracy
        
        # System prompt for medical accuracy
        self.system_prompt = """You are an expert medical AI assistant trained to generate 
accurate, safe, and explainable medical report summaries. 

CRITICAL RULES:
1. ONLY cite facts that have been verified by the knowledge base
2. Use "Based on the medical literature..." when citing verified sources
3. Explicitly mark uncertainty with "Evidence suggests..." or "Some sources indicate..."
4. NEVER make absolute claims about treatments curing conditions
5. ALWAYS recommend consulting healthcare providers for treatment decisions
6. Use patient-friendly language while maintaining accuracy
7. Include confidence indicators for all claims
8. Separate KNOWN facts from UNCLEAR/UNCERTAIN information
9. Provide context for why information matters to the patient

Format your response with:
- VERIFIED INFORMATION: Facts grounded in medical sources
- UNCERTAIN/PRELIMINARY: Information with limited evidence  
- RECOMMENDED ACTIONS: What patient should do next
- WHEN TO SEEK CARE: Red flags requiring immediate medical attention"""
    
    def generate_report_summary(
        self,
        patient_context: Dict,
        medical_findings: Dict,
        retrieved_context: List[Dict],
        structured_report: Dict
    ) -> Dict:
        """
        Generate a personalized medical report summary
        
        Args:
            patient_context: Patient demographics and history
            medical_findings: Extracted findings from reports
            retrieved_context: Verified medical context from RAG
            structured_report: Structured report data
            
        Returns:
            Generated summary with metadata
        """
        # Build context for the LLM
        context_text = self._build_context_prompt(
            patient_context,
            medical_findings,
            retrieved_context
        )
        
        try:
            if not self.api_available:
                # Generate professional demo response
                demo_summary = self._generate_demo_summary(patient_context, medical_findings)
                return {
                    "summary": demo_summary,
                    "model": self.model,
                    "tokens_used": 0,
                    "confidence": 0.6,
                    "requires_review": True,
                    "generation_method": "DEMO_MODE"
                }
            
            # Generate initial summary
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": context_text}
                ],
                temperature=self.temperature,
                max_tokens=2000
            )
            
            summary = response.choices[0].message.content
            
            return {
                "summary": summary,
                "model": self.model,
                "tokens_used": response.usage.total_tokens,
                "confidence": self._estimate_summary_confidence(retrieved_context),
                "requires_review": self._assess_review_need(summary, retrieved_context),
                "generation_method": "LLM_with_RAG"
            }
        
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            return {
                "summary": "Error generating summary",
                "error": str(e),
                "requires_review": True
            }
    
    def _build_context_prompt(
        self,
        patient_context: Dict,
        medical_findings: Dict,
        retrieved_context: List[Dict]
    ) -> str:
        """Build prompt for LLM with all context"""
        
        prompt = f"""
Please generate a medical report summary for the following patient context:

PATIENT INFORMATION:
- Age: {patient_context.get('age', 'Unknown')}
- Primary Conditions: {', '.join(patient_context.get('conditions', []))}
- Medications: {', '.join(patient_context.get('medications', []))}
- Allergies: {', '.join(patient_context.get('allergies', []))}

MEDICAL FINDINGS FROM REPORTS:
{json.dumps(medical_findings, indent=2)}

VERIFIED MEDICAL SOURCES:
"""
        
        # Add retrieved context
        for i, context in enumerate(retrieved_context, 1):
            prompt += f"\n{i}. Source: {context.get('source', 'Unknown')}\n"
            prompt += f"   Content: {context.get('content', '')[:200]}...\n"
            prompt += f"   Relevance: {context.get('relevance_score', 0):.2f}\n"
        
        prompt += """

REQUIREMENTS:
1. Write in clear, patient-friendly language
2. Clearly distinguish VERIFIED information from UNCERTAIN information
3. Include confidence indicators for all claims
4. Cite the sources used for verification
5. Provide clear next steps and when to seek emergency care
6. Use the VERIFIED/UNCERTAIN/ACTIONS format specified in system prompt"""
        
        return prompt
    
    def _generate_demo_summary(self, patient_context: Dict, medical_findings: Dict) -> str:
        """Generate a professional demo summary without API calls - sequential and point-wise"""
        
        # Extract key information
        lab_values = medical_findings.get("lab_values", [])
        age = patient_context.get("age", "Unknown")
        conditions = patient_context.get("conditions", [])
        medications = patient_context.get("medications", [])
        
        summary = ""
        
        # 1. PATIENT INFORMATION
        summary += "PATIENT INFORMATION\n"
        summary += "=" * 60 + "\n\n"
        summary += f"Age: {age} years old\n\n"
        if conditions:
            summary += "Medical Conditions:\n"
            for condition in conditions:
                summary += f"  • {condition}\n"
            summary += "\n"
        if medications:
            summary += "Current Medications:\n"
            for med in medications:
                summary += f"  • {med}\n"
            summary += "\n"
        
        # 2. LAB RESULTS - CRITICAL VALUES
        if lab_values:
            critical_labs = [lab for lab in lab_values if lab.get("status") == "critical"]
            if critical_labs:
                summary += "CRITICAL LAB VALUES - REQUIRES ATTENTION\n"
                summary += "-" * 60 + "\n\n"
                for lab in critical_labs:
                    name = lab.get("name", "").replace("_", " ").title()
                    value = lab.get("value", "N/A")
                    unit = lab.get("unit", "")
                    ref_range = lab.get("reference_range", "")
                    summary += f"Test: {name}\n"
                    summary += f"Your Value: {value} {unit}\n"
                    summary += f"Normal Range: {ref_range}\n"
                    summary += f"Status: CRITICAL\n"
                    summary += f"Action: Needs immediate doctor attention\n\n"
        
        # 3. LAB RESULTS - ABNORMAL VALUES
        if lab_values:
            abnormal_labs = [lab for lab in lab_values if lab.get("status") in ["abnormal", "high", "low"]]
            if abnormal_labs:
                summary += "ABNORMAL LAB VALUES\n"
                summary += "-" * 60 + "\n\n"
                for lab in abnormal_labs:
                    name = lab.get("name", "").replace("_", " ").title()
                    value = lab.get("value", "N/A")
                    unit = lab.get("unit", "")
                    ref_range = lab.get("reference_range", "")
                    summary += f"Test: {name}\n"
                    summary += f"Your Value: {value} {unit}\n"
                    summary += f"Normal Range: {ref_range}\n"
                    summary += f"Status: Slightly abnormal\n\n"
        
        # 4. LAB RESULTS - NORMAL VALUES
        if lab_values:
            normal_labs = [lab for lab in lab_values if lab.get("status") == "normal"]
            if normal_labs:
                summary += "NORMAL LAB VALUES\n"
                summary += "-" * 60 + "\n\n"
                for lab in normal_labs:
                    name = lab.get("name", "").replace("_", " ").title()
                    value = lab.get("value", "N/A")
                    unit = lab.get("unit", "")
                    summary += f"{name}: {value} {unit} ✓\n\n"
        
        # 5. CONDITION EDUCATION
        if conditions:
            summary += "UNDERSTANDING YOUR CONDITIONS\n"
            summary += "-" * 60 + "\n\n"
            
            condition_info = {
                "diabetes": "Diabetes happens when your blood sugar stays too high. This can damage your heart, kidneys, and eyes over time. Managing it with medication, healthy eating, and exercise is important.",
                "hypertension": "High blood pressure (hypertension) means your heart is working harder than it should. This can damage blood vessels and your heart. Keeping it controlled prevents serious complications.",
                "heart disease": "Heart disease means your heart isn't getting enough blood. This is serious and needs careful management with medication and lifestyle changes.",
                "kidney disease": "Your kidneys filter waste from your blood. If they're not working well, waste builds up in your body. Managing this prevents further damage.",
                "asthma": "Asthma makes your airways narrow, making it hard to breathe. Triggers vary by person. Having a rescue inhaler and knowing your triggers helps.",
                "arthritis": "Arthritis is inflammation in your joints causing pain and stiffness. Managing pain and staying active helps."
            }
            
            for condition in conditions:
                condition_lower = condition.lower()
                for key, explanation in condition_info.items():
                    if key in condition_lower:
                        summary += f"{condition}:\n"
                        summary += f"{explanation}\n\n"
        
        # 6. WHAT YOU SHOULD DO
        summary += "WHAT YOU SHOULD DO\n"
        summary += "-" * 60 + "\n\n"
        summary += "1. Schedule an appointment with your doctor\n"
        summary += "   Bring this summary with you to discuss results\n\n"
        summary += "2. Bring all medications to your appointment\n"
        summary += "   Your doctor needs to review them\n\n"
        summary += "3. Ask questions about test results you don't understand\n"
        summary += "   Make sure you know what each result means\n\n"
        summary += "4. Ask about medication changes\n"
        summary += "   Follow your doctor's advice on new or changed medications\n\n"
        summary += "5. Discuss lifestyle changes\n"
        summary += "   Diet, exercise, stress management, sleep\n\n"
        summary += "6. Keep track of how you feel\n"
        summary += "   Write down new symptoms before your appointment\n\n"
        summary += "7. Schedule follow-up appointments\n"
        summary += "   Ask when you need to come back\n\n"
        
        # 7. EMERGENCY WARNING SIGNS
        summary += "SEEK IMMEDIATE MEDICAL HELP IF YOU EXPERIENCE\n"
        summary += "-" * 60 + "\n\n"
        summary += "• Chest pain or pressure\n\n"
        summary += "• Severe shortness of breath\n\n"
        summary += "• Confusion or difficulty thinking clearly\n\n"
        summary += "• Severe headache with stiff neck\n\n"
        summary += "• Severe dizziness or fainting\n\n"
        summary += "• Loss of consciousness\n\n"
        summary += "• Severe bleeding that won't stop\n\n"
        summary += "• Signs of stroke:\n"
        summary += "  - Face drooping\n"
        summary += "  - Arm weakness or numbness\n"
        summary += "  - Speech difficulty\n\n"
        summary += "Call 911 or go to emergency room immediately\n\n"
        
        # 8. IMPORTANT REMINDER
        summary += "=" * 60 + "\n\n"
        summary += "IMPORTANT REMINDER\n\n"
        summary += "This is a preliminary assessment.\n\n"
        summary += "A physician must review all findings for clinical decision-making.\n\n"
        summary += "Do not delay medical care.\n\n"
        summary += "Schedule your appointment as soon as possible.\n\n"
        summary += "Generated: Demo Mode (using sample medical data for demonstration)"
        
        return summary
    
    def _estimate_summary_confidence(self, retrieved_context: List[Dict]) -> float:
        """Estimate confidence based on supporting evidence"""
        if not retrieved_context:
            return 0.2
        
        avg_relevance = sum(c.get('relevance_score', 0) for c in retrieved_context) / len(retrieved_context)
        verified_count = sum(1 for c in retrieved_context if c.get('fact_checked', False))
        
        confidence = (avg_relevance * 0.6) + ((verified_count / len(retrieved_context)) * 0.4)
        return min(1.0, confidence)
    
    def _assess_review_need(self, summary: str, retrieved_context: List[Dict]) -> bool:
        """Determine if human review is needed"""
        # Flag for review if:
        # 1. Few supporting sources
        if len(retrieved_context) < 2:
            return True
        
        # 2. Low average relevance
        if retrieved_context:
            avg_relevance = sum(c.get('relevance_score', 0) for c in retrieved_context) / len(retrieved_context)
            if avg_relevance < 0.5:
                return True
        
        # 3. Uncertain language dominance
        uncertain_phrases = ['may', 'might', 'possibly', 'unclear', 'unknown']
        uncertain_count = sum(summary.lower().count(phrase) for phrase in uncertain_phrases)
        if uncertain_count > len(summary.split()) * 0.1:  # More than 10% uncertainty phrases
            return True
        
        return False
    
    def generate_key_messages(
        self,
        summary: str,
        patient_literacy: str
    ) -> List[str]:
        """
        Extract key messages from summary for patient
        
        Args:
            summary: Generated summary text
            patient_literacy: Patient literacy level
            
        Returns:
            List of key messages adapted to literacy level
        """
        # Use LLM to extract key points
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": f"Extract 3-5 key takeaway messages from the following medical summary. Use a {patient_literacy} literacy level. Format as a numbered list."
                    },
                    {"role": "user", "content": summary}
                ],
                temperature=0.3,
                max_tokens=300
            )
            
            messages_text = response.choices[0].message.content
            # Parse messages
            messages = [msg.strip() for msg in messages_text.split('\n') if msg.strip() and any(c.isalpha() for c in msg)]
            
            return messages[:5]  # Return top 5
        
        except Exception as e:
            logger.error(f"Error extracting key messages: {str(e)}")
            return ["Consult your healthcare provider for detailed medical information"]
    
    def explain_findings(
        self,
        finding: str,
        condition: str,
        literacy_level: str
    ) -> str:
        """
        Generate patient-friendly explanation of a finding
        
        Args:
            finding: Medical finding to explain
            condition: Patient's condition
            literacy_level: Patient literacy level
            
        Returns:
            Patient-friendly explanation
        """
        try:
            prompt = f"""Explain this medical finding in {literacy_level} terms for a patient with {condition}:

Finding: {finding}

Guidelines:
- Use simple language
- Explain what it means for the patient
- Avoid unnecessary jargon
- Be reassuring but honest
- Include what they should do about it"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a medical educator explaining findings to patients."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            logger.error(f"Error explaining finding: {str(e)}")
            return "Please consult your healthcare provider for this information"
    
    def generate_safety_warnings(
        self,
        symptoms: List[str],
        conditions: List[str]
    ) -> List[Dict]:
        """
        Generate safety warnings for critical symptoms
        
        Args:
            symptoms: Patient symptoms
            conditions: Patient conditions
            
        Returns:
            List of safety warnings
        """
        # Red flag symptoms that always need immediate attention
        red_flags = {
            'chest pain': 'SEEK EMERGENCY CARE - Could indicate heart attack',
            'severe headache': 'SEEK EMERGENCY CARE - Could indicate stroke or serious condition',
            'difficulty breathing': 'SEEK EMERGENCY CARE - Could indicate respiratory emergency',
            'severe abdominal pain': 'SEEK EMERGENCY CARE - Could indicate serious abdominal issue',
            'loss of consciousness': 'SEEK EMERGENCY CARE IMMEDIATELY',
            'severe bleeding': 'SEEK EMERGENCY CARE IMMEDIATELY',
            'severe allergic reaction': 'SEEK EMERGENCY CARE OR CALL 911'
        }
        
        warnings = []
        
        for symptom in symptoms:
            symptom_lower = symptom.lower()
            for red_flag, warning in red_flags.items():
                if red_flag in symptom_lower:
                    warnings.append({
                        "symptom": symptom,
                        "severity": "CRITICAL",
                        "action": warning,
                        "when": "IMMEDIATELY"
                    })
        
        return warnings


class ResponseValidator:
    """Validate LLM responses for medical accuracy and safety"""
    
    def validate_response(
        self,
        response: str,
        retrieved_context: List[Dict],
        patient_conditions: List[str]
    ) -> Dict:
        """
        Validate LLM response for safety and accuracy
        
        Args:
            response: Generated response to validate
            retrieved_context: Context used for generation
            patient_conditions: Patient's conditions
            
        Returns:
            Validation results
        """
        issues = []
        validation_score = 1.0
        
        # Check for unsupported claims
        if len(retrieved_context) < 2:
            issues.append({
                "type": "INSUFFICIENT_SOURCES",
                "severity": "HIGH",
                "message": "Response based on fewer than 2 verified sources"
            })
            validation_score -= 0.3
        
        # Check for appropriate disclaimers
        if "consult" not in response.lower() and "doctor" not in response.lower():
            issues.append({
                "type": "MISSING_DISCLAIMER",
                "severity": "MEDIUM",
                "message": "Response should include recommendation to consult healthcare provider"
            })
            validation_score -= 0.1
        
        # Check for absolute claims
        absolute_phrases = [
            "will definitely", "guaranteed", "100% cure", "always works"
        ]
        for phrase in absolute_phrases:
            if phrase.lower() in response.lower():
                issues.append({
                    "type": "ABSOLUTE_CLAIM",
                    "severity": "CRITICAL",
                    "message": f"Contains absolute claim: '{phrase}'"
                })
                validation_score -= 0.5
        
        return {
            "is_valid": validation_score > 0.5,
            "validation_score": max(0, validation_score),
            "issues": issues,
            "requires_human_review": validation_score < 0.7,
            "recommendation": "APPROVE" if validation_score > 0.7 else "REVIEW_REQUIRED"
        }
