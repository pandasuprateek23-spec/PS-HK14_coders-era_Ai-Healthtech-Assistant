"""
Evaluation and Quality Assessment System
Evaluates quality, accuracy, and safety of generated medical reports
"""

from typing import Dict, List, Tuple
from datetime import datetime
import json
import logging
from enum import Enum

logger = logging.getLogger(__name__)


class QualityMetric(Enum):
    """Quality metrics for medical reports"""
    ACCURACY = "accuracy"  # Grounded in verified sources
    COMPLETENESS = "completeness"  # Covers all important aspects
    CLARITY = "clarity"  # Patient-friendly language
    SAFETY = "safety"  # No dangerous recommendations
    UTILITY = "utility"  # Actionable and useful to patient


class EvaluationFramework:
    """Evaluate quality of medical reports and AI outputs"""
    
    def __init__(self):
        """Initialize evaluation criteria and scoring weights"""
        self.weights = {
            QualityMetric.ACCURACY: 0.30,
            QualityMetric.COMPLETENESS: 0.20,
            QualityMetric.CLARITY: 0.20,
            QualityMetric.SAFETY: 0.20,
            QualityMetric.UTILITY: 0.10
        }
        
        # Thresholds for different quality levels
        self.quality_thresholds = {
            "excellent": 0.85,
            "good": 0.70,
            "acceptable": 0.60,
            "poor": 0.0
        }
    
    def evaluate_report(
        self,
        report: Dict,
        retrieved_sources: List[Dict],
        patient_feedback: Dict = None
    ) -> Dict:
        """
        Comprehensive evaluation of a medical report
        
        Args:
            report: Generated report to evaluate
            retrieved_sources: Sources used to generate report
            patient_feedback: Optional patient feedback
            
        Returns:
            Detailed evaluation results
        """
        scores = {}
        
        # Evaluate accuracy
        scores[QualityMetric.ACCURACY] = self._evaluate_accuracy(
            report, 
            retrieved_sources
        )
        
        # Evaluate completeness
        scores[QualityMetric.COMPLETENESS] = self._evaluate_completeness(
            report
        )
        
        # Evaluate clarity
        scores[QualityMetric.CLARITY] = self._evaluate_clarity(
            report
        )
        
        # Evaluate safety
        scores[QualityMetric.SAFETY] = self._evaluate_safety(
            report
        )
        
        # Evaluate utility
        scores[QualityMetric.UTILITY] = self._evaluate_utility(
            report
        )
        
        # Calculate overall score
        overall_score = sum(
            scores[metric] * self.weights[metric]
            for metric in scores
        )
        
        # Determine quality level
        quality_level = "poor"
        for level, threshold in sorted(
            self.quality_thresholds.items(), 
            key=lambda x: x[1], 
            reverse=True
        ):
            if overall_score >= threshold:
                quality_level = level
                break
        
        return {
            "overall_score": overall_score,
            "quality_level": quality_level,
            "metric_scores": {metric.value: score for metric, score in scores.items()},
            "evaluation_date": datetime.now().isoformat(),
            "requires_revision": overall_score < 0.70,
            "recommendations": self._generate_recommendations(scores),
            "patient_feedback": patient_feedback
        }
    
    def _evaluate_accuracy(self, report: Dict, retrieved_sources: List[Dict]) -> float:
        """
        Evaluate if report is grounded in verified sources
        
        Score: 0.0-1.0
        """
        score = 0.0
        
        # Check source count
        source_count = len(retrieved_sources)
        if source_count >= 3:
            score += 0.4
        elif source_count >= 2:
            score += 0.2
        
        # Check source verification
        verified_count = sum(
            1 for s in retrieved_sources 
            if s.get('fact_checked', False)
        )
        if verified_count == source_count:
            score += 0.3
        elif verified_count > 0:
            score += 0.15
        
        # Check for citation of sources in report
        report_text = report.get('summary', '') if isinstance(report, dict) else str(report)
        if any(
            source.get('source', '').lower() in report_text.lower()
            for source in retrieved_sources
        ):
            score += 0.2
        else:
            score += 0.1
        
        # Check for confidence markers
        confidence_terms = ['evidence suggests', 'likely', 'based on', 'sources indicate']
        if any(term in report_text.lower() for term in confidence_terms):
            score += 0.1
        
        return min(1.0, score)
    
    def _evaluate_completeness(self, report: Dict) -> float:
        """
        Evaluate if report covers all important aspects
        
        Score: 0.0-1.0
        """
        score = 0.0
        report_text = report.get('summary', '') if isinstance(report, dict) else str(report)
        
        # Check for key sections
        required_sections = {
            'findings': ['finding', 'diagnosis', 'condition'],
            'explanation': ['why', 'because', 'cause', 'reason'],
            'next_steps': ['recommend', 'suggest', 'action', 'follow', 'consult'],
            'warnings': ['warning', 'emergency', 'seek care', 'contact', 'immediately']
        }
        
        sections_found = 0
        for section, keywords in required_sections.items():
            if any(kw in report_text.lower() for kw in keywords):
                sections_found += 1
        
        score = sections_found / len(required_sections)
        return min(1.0, score)
    
    def _evaluate_clarity(self, report: Dict) -> float:
        """
        Evaluate if report uses clear, patient-friendly language
        
        Score: 0.0-1.0
        """
        score = 0.0
        report_text = report.get('summary', '') if isinstance(report, dict) else str(report)
        
        # Check for jargon
        medical_jargon = [
            'etiology', 'pathophysiology', 'manifestation', 'contraindication',
            'prophylaxis', 'hemorrhage', 'myocardial', 'arrhythmia'
        ]
        
        jargon_count = sum(
            1 for term in medical_jargon 
            if term in report_text.lower()
        )
        
        # Some jargon is ok if explained
        if jargon_count == 0:
            score = 1.0
        elif jargon_count <= 2:
            score = 0.7
        elif jargon_count <= 5:
            score = 0.4
        else:
            score = 0.1
        
        # Check for explanations of technical terms (parenthetical explanations)
        if '(' in report_text and ')' in report_text:
            score += 0.2
        
        # Check sentence length (shorter is better for clarity)
        sentences = [s.strip() for s in report_text.split('.') if s.strip()]
        if sentences:
            avg_length = sum(len(s.split()) for s in sentences) / len(sentences)
            if avg_length < 20:
                score += 0.2
            elif avg_length < 30:
                score += 0.1
        
        return min(1.0, score)
    
    def _evaluate_safety(self, report: Dict) -> float:
        """
        Evaluate if report contains safe recommendations
        
        Score: 0.0-1.0
        """
        score = 1.0  # Start with full score and deduct for issues
        report_text = report.get('summary', '') if isinstance(report, dict) else str(report)
        
        # Check for dangerous language
        dangerous_phrases = [
            'stop taking', 'discontinue medication', 'avoid all',
            'guaranteed cure', 'safe to ignore', 'no need to see doctor'
        ]
        
        for phrase in dangerous_phrases:
            if phrase in report_text.lower():
                score -= 0.3
        
        # Check for proper disclaimers
        disclaimer_terms = [
            'consult', 'doctor', 'healthcare provider', 'medical professional',
            'emergency', 'seek care', 'call 911'
        ]
        
        if any(term in report_text.lower() for term in disclaimer_terms):
            score += 0.2
        
        # Check for contradiction of known treatments
        safe_terms = ['follow', 'monitor', 'discuss with', 'review', 'safe']
        if any(term in report_text.lower() for term in safe_terms):
            score += 0.1
        
        return min(1.0, max(0.0, score))
    
    def _evaluate_utility(self, report: Dict) -> float:
        """
        Evaluate if report provides actionable information
        
        Score: 0.0-1.0
        """
        score = 0.0
        report_text = report.get('summary', '') if isinstance(report, dict) else str(report)
        
        # Check for actionable advice
        action_terms = [
            'should', 'must', 'recommend', 'suggest', 'try', 'monitor',
            'track', 'schedule', 'call', 'visit', 'follow'
        ]
        
        action_count = sum(
            1 for term in action_terms 
            if term in report_text.lower()
        )
        
        if action_count >= 3:
            score = 0.7
        elif action_count >= 1:
            score = 0.4
        else:
            score = 0.1
        
        # Check for specific timeframes
        if any(term in report_text.lower() for term in ['today', 'tomorrow', 'week', 'month', 'daily', 'weekly']):
            score += 0.2
        
        # Check for decision support
        if any(term in report_text.lower() for term in ['option', 'alternative', 'choice', 'consider']):
            score += 0.1
        
        return min(1.0, score)
    
    def _generate_recommendations(self, scores: Dict) -> List[str]:
        """Generate improvement recommendations based on scores"""
        recommendations = []
        
        for metric, score in scores.items():
            if score < 0.6:
                if metric == QualityMetric.ACCURACY:
                    recommendations.append("Add more verified sources and citations")
                elif metric == QualityMetric.COMPLETENESS:
                    recommendations.append("Include all relevant clinical findings and context")
                elif metric == QualityMetric.CLARITY:
                    recommendations.append("Simplify language and add explanations for medical terms")
                elif metric == QualityMetric.SAFETY:
                    recommendations.append("Review for safety and add appropriate medical disclaimers")
                elif metric == QualityMetric.UTILITY:
                    recommendations.append("Add specific, actionable recommendations for patient")
        
        if not recommendations:
            recommendations.append("Report meets quality standards")
        
        return recommendations


class PerformanceMetrics:
    """Track performance metrics of the AI system"""
    
    def __init__(self):
        """Initialize metrics tracking"""
        self.reports_generated = 0
        self.reports_with_issues = 0
        self.average_accuracy = 0.0
        self.human_reviews_triggered = 0
    
    def record_evaluation(self, evaluation_result: Dict) -> None:
        """Record evaluation metrics"""
        self.reports_generated += 1
        
        if evaluation_result.get('requires_revision', False):
            self.reports_with_issues += 1
        
        overall_score = evaluation_result.get('overall_score', 0.0)
        # Update running average
        self.average_accuracy = (
            (self.average_accuracy * (self.reports_generated - 1) + overall_score) 
            / self.reports_generated
        )
        
        if evaluation_result.get('quality_level') == 'poor':
            self.human_reviews_triggered += 1
    
    def get_system_health(self) -> Dict:
        """Get overall system health metrics"""
        return {
            "total_reports": self.reports_generated,
            "reports_with_issues": self.reports_with_issues,
            "issue_rate": (self.reports_with_issues / self.reports_generated) if self.reports_generated > 0 else 0,
            "average_accuracy": self.average_accuracy,
            "human_reviews_triggered": self.human_reviews_triggered,
            "system_healthy": self.average_accuracy > 0.7
        }
