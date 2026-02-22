"""
Information Extraction System
Extracts and structures key medical findings from patient reports
"""

from typing import List, Dict, Any
import json
import re
from pydantic import BaseModel, Field
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MedicalValue(BaseModel):
    """Structured medical measurement"""
    name: str
    value: str
    unit: str
    reference_range: str = ""
    status: str = Field(default="normal", description="normal, abnormal, critical")
    date: str = ""


class MedicalFinding(BaseModel):
    """Structured medical finding"""
    category: str
    finding: str
    severity: str = Field(default="moderate", description="mild, moderate, severe, critical")
    evidence_level: str = Field(default="unknown", description="high, medium, low, unknown")
    requires_followup: bool = False


class Trend(BaseModel):
    """Medical trend over time"""
    parameter: str
    direction: str = Field(description="improving, stable, worsening, fluctuating")
    change_percentage: float
    time_period: str
    clinical_significance: str = Field(default="not_significant")


class StructuredMedicalReport(BaseModel):
    """Fully structured medical report"""
    patient_id: str = ""
    report_date: str
    key_findings: List[MedicalFinding]
    lab_values: List[MedicalValue]
    trends: List[Trend]
    diagnoses: List[str]
    medications: List[str]
    allergies: List[str]
    recommendations: List[str]
    risk_factors: List[str]
    follow_up_required: bool
    extracted_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class InformationExtractor:
    """Extract and structure medical information from text reports"""
    
    def __init__(self):
        """Initialize extraction patterns and rules"""
        self.lab_value_pattern = r'(\w+(?:\s+\w+)?)\s*[:\-]?\s*([\d.]+)\s*([a-zA-Z%/]*)'
        self.finding_keywords = {
            'high': ['elevated', 'increased', 'high', 'hyper'],
            'low': ['decreased', 'low', 'hypo'],
            'abnormal': ['abnormal', 'irregular', 'unusual'],
            'critical': ['critical', 'severe', 'emergency']
        }
    
    def extract_lab_values(self, text: str) -> List[MedicalValue]:
        """
        Extract lab values from medical text
        
        Args:
            text: Medical report text
            
        Returns:
            List of extracted lab values
        """
        values = []
        
        # Common lab patterns
        lab_patterns = {
            'glucose': (r'(?:glucose|blood sugar)\s*[:\-]?\s*([\d.]+)\s*([a-zA-Z/]*)', 'mg/dL', '70-100'),
            'hemoglobin': (r'(?:hemoglobin|HB|Hgb)\s*[:\-]?\s*([\d.]+)\s*([a-zA-Z/]*)', 'g/dL', '13.5-17.5'),
            'cholesterol': (r'(?:cholesterol|TC)\s*[:\-]?\s*([\d.]+)\s*([a-zA-Z/]*)', 'mg/dL', '<200'),
            'creatinine': (r'(?:creatinine)\s*[:\-]?\s*([\d.]+)\s*([a-zA-Z/]*)', 'mg/dL', '0.7-1.3'),
            'blood_pressure': (r'(?:blood pressure|BP)\s*[:\-]?\s*([\d.]+)\s*/\s*([\d.]+)\s*([a-zA-Z/]*)', 'mmHg', '120/80'),
        }
        
        for lab_name, (pattern, unit, ref_range) in lab_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    value = match.group(1)
                    
                    # Determine status (simplified)
                    status = self._determine_value_status(lab_name, float(value))
                    
                    values.append(MedicalValue(
                        name=lab_name,
                        value=value,
                        unit=unit,
                        reference_range=ref_range,
                        status=status
                    ))
                except (ValueError, IndexError):
                    continue
        
        return values
    
    def _determine_value_status(self, lab_name: str, value: float) -> str:
        """Determine if a lab value is normal, abnormal, or critical"""
        ranges = {
            'glucose': {'normal': (70, 100), 'abnormal': (100, 126), 'critical': (126, 500)},
            'hemoglobin': {'normal': (13.5, 17.5), 'abnormal': (10, 13.5), 'critical': (0, 10)},
            'cholesterol': {'normal': (0, 200), 'abnormal': (200, 240), 'critical': (240, 500)},
        }
        
        if lab_name in ranges:
            thresholds = ranges[lab_name]
            for status, (low, high) in thresholds.items():
                if low <= value <= high:
                    return status
        
        return "unknown"
    
    def extract_findings(self, text: str) -> List[MedicalFinding]:
        """
        Extract key medical findings from text
        
        Args:
            text: Medical report text
            
        Returns:
            List of extracted findings
        """
        findings = []
        
        # Pattern for findings
        finding_pattern = r'(?:finding|diagnosis|observation|noted|revealed)[:\-]?\s*([^.!?\n]+)'
        
        matches = re.finditer(finding_pattern, text, re.IGNORECASE)
        for match in matches:
            finding_text = match.group(1).strip()
            
            # Determine severity
            severity = "moderate"
            for sev_level, keywords in self.finding_keywords.items():
                if any(kw in finding_text.lower() for kw in keywords):
                    severity = sev_level
                    break
            
            findings.append(MedicalFinding(
                category="clinical",
                finding=finding_text,
                severity=severity,
                requires_followup="follow" in finding_text.lower()
            ))
        
        return findings
    
    def extract_trends(self, text: str) -> List[Trend]:
        """
        Extract medical trends from text
        
        Args:
            text: Medical report text
            
        Returns:
            List of detected trends
        """
        trends = []
        
        # Pattern for trends
        trend_patterns = {
            'improving': r'(?:improving|better|resolved|declining|recovered)\s+(\w+)',
            'worsening': r'(?:worsening|worse|deteriorating|declining)\s+(\w+)',
            'stable': r'(?:stable|unchanged|consistent)\s+(\w+)',
        }
        
        for direction, pattern in trend_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                parameter = match.group(1)
                trends.append(Trend(
                    parameter=parameter,
                    direction=direction,
                    change_percentage=0.0,
                    time_period="last visit"
                ))
        
        return trends
    
    def extract_medications(self, text: str) -> List[str]:
        """Extract medication names from text"""
        medications = []
        
        # Common medication patterns
        med_pattern = r'(?:taking|prescribed|medication|drug)[:\-]?\s*([^.,\n]+)'
        matches = re.finditer(med_pattern, text, re.IGNORECASE)
        
        for match in matches:
            med_text = match.group(1).strip()
            # Split by common separators
            for med in re.split(r'[,;/]', med_text):
                med = med.strip()
                if med and len(med) > 2:
                    medications.append(med)
        
        return list(set(medications))  # Remove duplicates
    
    def extract_allergies(self, text: str) -> List[str]:
        """Extract allergies from text"""
        allergies = []
        
        # Allergy patterns
        allergy_pattern = r'(?:allerg|intoleran)[^.]*?(?:to|:)\s*([^.,\n]+)'
        matches = re.finditer(allergy_pattern, text, re.IGNORECASE)
        
        for match in matches:
            allergy = match.group(1).strip()
            allergies.append(allergy)
        
        return list(set(allergies))
    
    def extract_recommendations(self, text: str) -> List[str]:
        """Extract clinical recommendations from text"""
        recommendations = []
        
        # Recommendation patterns
        rec_pattern = r'(?:recommend|suggest|advise|should)[^.]*?(?:to|that)[:\-]?\s*([^.]+)'
        matches = re.finditer(rec_pattern, text, re.IGNORECASE)
        
        for match in matches:
            rec = match.group(1).strip()
            if rec:
                recommendations.append(rec)
        
        return recommendations
    
    def extract_risk_factors(self, text: str) -> List[str]:
        """Extract risk factors from text"""
        risk_factors = []
        
        # Risk factor patterns
        risk_pattern = r'(?:risk factor|risk of|predisposed|susceptible|vulnerable)[:\-]?\s*([^.]+)'
        matches = re.finditer(risk_pattern, text, re.IGNORECASE)
        
        for match in matches:
            risk = match.group(1).strip()
            if risk:
                risk_factors.append(risk)
        
        return risk_factors
    
    def parse_complete_report(self, text: str, patient_id: str = "") -> StructuredMedicalReport:
        """
        Parse a complete medical report into structured format
        
        Args:
            text: Full medical report text
            patient_id: Patient identifier
            
        Returns:
            Structured medical report
        """
        return StructuredMedicalReport(
            patient_id=patient_id,
            report_date=datetime.now().isoformat(),
            key_findings=self.extract_findings(text),
            lab_values=self.extract_lab_values(text),
            trends=self.extract_trends(text),
            diagnoses=[],  # Would be extracted from text
            medications=self.extract_medications(text),
            allergies=self.extract_allergies(text),
            recommendations=self.extract_recommendations(text),
            risk_factors=self.extract_risk_factors(text),
            follow_up_required=any(
                "follow" in str(f).lower() 
                for f in self.extract_findings(text)
            )
        )
    
    def to_json(self, report: StructuredMedicalReport) -> str:
        """Convert report to JSON string"""
        return json.dumps(report.dict(), indent=2, default=str)
