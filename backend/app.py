"""
Flask API Server
Main application server with REST endpoints for medical report generation
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from datetime import datetime
import logging
from typing import Dict, List

# Import our modules
from rag_system import MedicalRAG, FactVerifier
from hallucination_control import HallucinationDetector, ConfidenceScorer
from information_extraction import InformationExtractor
from personalization import PersonalizationEngine, PatientContext, LiteracyLevel, AgeGroup
from llm_integration import MedicalReportGenerator, ResponseValidator
from evaluation import EvaluationFramework, PerformanceMetrics

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Enhanced CORS configuration for mobile access
CORS(app, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "expose_headers": ["Content-Type"],
        "max_age": 3600,
        "supports_credentials": False
    }
})

# Initialize all system components
rag_system = MedicalRAG(db_path="./chroma_db")
fact_verifier = FactVerifier(rag_system)
hallucination_detector = HallucinationDetector()
confidence_scorer = ConfidenceScorer()
extractor = InformationExtractor()
personalization = PersonalizationEngine()
report_generator = MedicalReportGenerator()
response_validator = ResponseValidator()
evaluation_framework = EvaluationFramework()
performance_metrics = PerformanceMetrics()


class MedicalReportPipeline:
    """Complete pipeline for processing medical reports"""
    
    def process_medical_report(
        self,
        raw_report: str,
        patient_context: Dict
    ) -> Dict:
        """
        Process a medical report through the complete pipeline
        
        Args:
            raw_report: Raw medical report text
            patient_context: Patient demographics and context
            
        Returns:
            Complete processed report with summary, analysis, and recommendations
        """
        
        result = {
            "status": "processing",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Step 1: Extract structured information
            logger.info("Step 1: Extracting structured information...")
            structured_report = extractor.parse_complete_report(
                raw_report,
                patient_id=patient_context.get('patient_id', '')
            )
            result["structured_data"] = structured_report.dict()
            
            # Step 2: Retrieve verified medical context
            logger.info("Step 2: Retrieving verified medical context...")
            query = f"{' '.join([f['finding'] for f in structured_report.key_findings])} {' '.join(structured_report.diagnoses)}"
            retrieved_context = rag_system.retrieve_medical_context(query, top_k=5)
            result["retrieved_sources"] = retrieved_context
            
            # Step 3: Verify medical claims
            logger.info("Step 3: Verifying medical claims...")
            claims = [f.finding for f in structured_report.key_findings]
            verified_claims = fact_verifier.verify_medical_claims(claims, query)
            result["verified_claims"] = verified_claims
            
            # Step 4: Detect hallucinations
            logger.info("Step 4: Detecting potential hallucinations...")
            hallucination_report = hallucination_detector.detect_hallucinations(
                raw_report,
                verified_claims
            )
            result["hallucination_analysis"] = hallucination_report
            
            # Step 5: Generate LLM summary
            logger.info("Step 5: Generating report summary with LLM...")
            if hallucination_report["recommendation"] == "REQUIRES_REVIEW":
                logger.warning("High hallucination risk detected - requiring human review")
                result["requires_human_review"] = True
            
            summary_result = report_generator.generate_report_summary(
                patient_context=patient_context,
                medical_findings=structured_report.dict(),
                retrieved_context=retrieved_context,
                structured_report=structured_report.dict()
            )
            result["generated_summary"] = summary_result
            
            # Step 6: Validate response
            logger.info("Step 6: Validating generated response...")
            validation = response_validator.validate_response(
                summary_result.get('summary', ''),
                retrieved_context,
                structured_report.diagnoses
            )
            result["validation"] = validation
            
            # Step 7: Personalize explanation
            logger.info("Step 7: Personalizing explanation for patient...")
            patient = PatientContext(
                patient_id=patient_context.get('patient_id', ''),
                age=patient_context.get('age', 50),
                literacy_level=LiteracyLevel(patient_context.get('literacy_level', 'intermediate')),
                primary_conditions=patient_context.get('conditions', []),
                medications=patient_context.get('medications', []),
                language=patient_context.get('language', 'en')
            )
            
            personalized_summary = personalization.personalize_explanation(
                summary_result.get('summary', ''),
                patient
            )
            result["personalized_summary"] = personalized_summary
            
            # Step 8: Generate key messages
            logger.info("Step 8: Generating key messages...")
            key_messages = report_generator.generate_key_messages(
                personalized_summary,
                patient.literacy_level.value
            )
            result["key_messages"] = key_messages
            
            # Step 9: Generate safety warnings
            logger.info("Step 9: Generating safety warnings...")
            symptoms = [f.finding for f in structured_report.key_findings]
            safety_warnings = report_generator.generate_safety_warnings(
                symptoms,
                patient_context.get('conditions', [])
            )
            result["safety_warnings"] = safety_warnings
            
            # Step 10: Evaluate report quality
            logger.info("Step 10: Evaluating report quality...")
            evaluation = evaluation_framework.evaluate_report(
                result["personalized_summary"],
                retrieved_context
            )
            result["quality_evaluation"] = evaluation
            
            # Record metrics
            performance_metrics.record_evaluation(evaluation)
            
            result["status"] = "completed"
            result["success"] = True
            result["system_health"] = performance_metrics.get_system_health()
            
        except Exception as e:
            logger.error(f"Error processing report: {str(e)}", exc_info=True)
            result["status"] = "error"
            result["error"] = str(e)
            result["success"] = False
        
        return result


# Initialize pipeline
pipeline = MedicalReportPipeline()


# ==================== FRONTEND ROUTE ====================
@app.route('/', methods=['GET'])
def index():
    """Serve the frontend HTML"""
    try:
        frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'index.html')
        with open(frontend_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"<h1>Error loading frontend</h1><p>{str(e)}</p>", 500


# ==================== API ENDPOINTS ====================

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "system_health": performance_metrics.get_system_health()
    })


@app.route('/api/process-report', methods=['POST'])
def process_report():
    """
    Process a medical report and generate personalized summary
    
    Request body:
    {
        "raw_report": "Medical report text",
        "patient_context": {
            "patient_id": "P123",
            "age": 55,
            "conditions": ["diabetes", "hypertension"],
            "medications": ["metformin", "lisinopril"],
            "allergies": ["penicillin"],
            "literacy_level": "basic"
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'raw_report' not in data:
            return jsonify({
                "error": "Missing required field: raw_report",
                "success": False
            }), 400
        
        raw_report = data.get('raw_report')
        patient_context = data.get('patient_context', {})
        
        # Validate patient context
        if 'age' not in patient_context:
            patient_context['age'] = 50  # Default
        if 'literacy_level' not in patient_context:
            patient_context['literacy_level'] = 'intermediate'
        
        # Process report through pipeline
        result = pipeline.process_medical_report(raw_report, patient_context)
        
        return jsonify(result), 200 if result.get('success') else 400
    
    except Exception as e:
        logger.error(f"Error in /api/process-report: {str(e)}", exc_info=True)
        return jsonify({
            "error": str(e),
            "success": False
        }), 500


@app.route('/api/add-knowledge-source', methods=['POST'])
def add_knowledge_source():
    """
    Add a verified medical document to the knowledge base
    
    Request body:
    {
        "document_path": "path/to/document.pdf",
        "source": "Mayo Clinic"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'document_path' not in data or 'source' not in data:
            return jsonify({
                "error": "Missing required fields: document_path, source",
                "success": False
            }), 400
        
        chunks_added = rag_system.add_medical_document(
            file_path=data.get('document_path'),
            source=data.get('source')
        )
        
        return jsonify({
            "success": True,
            "chunks_added": chunks_added,
            "source": data.get('source'),
            "timestamp": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Error in /api/add-knowledge-source: {str(e)}", exc_info=True)
        return jsonify({
            "error": str(e),
            "success": False
        }), 500


@app.route('/api/verify-claim', methods=['POST'])
def verify_claim():
    """
    Verify a medical claim against knowledge base
    
    Request body:
    {
        "claim": "Medical claim to verify",
        "query": "Related medical condition/symptom"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'claim' not in data:
            return jsonify({
                "error": "Missing required field: claim",
                "success": False
            }), 400
        
        claim = data.get('claim')
        query = data.get('query', claim)
        
        # Retrieve evidence
        evidence = rag_system.retrieve_medical_context(query, top_k=3)
        
        # Verify claim
        verification = fact_verifier.verify_medical_claims([claim], query)[0]
        
        return jsonify({
            "success": True,
            "claim": claim,
            "verification": verification,
            "evidence_sources": evidence,
            "timestamp": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Error in /api/verify-claim: {str(e)}", exc_info=True)
        return jsonify({
            "error": str(e),
            "success": False
        }), 500


@app.route('/api/system-metrics', methods=['GET'])
def system_metrics():
    """Get system health and performance metrics"""
    return jsonify({
        "success": True,
        "metrics": performance_metrics.get_system_health(),
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/api/doctor-review', methods=['POST'])
def doctor_review():
    """
    Interface for doctors to review and validate AI outputs
    
    Request body:
    {
        "report_id": "R123",
        "ai_summary": "Generated summary",
        "doctor_feedback": "Feedback from doctor",
        "approval_status": "approved|needs_revision|rejected",
        "comments": "Additional comments"
    }
    """
    try:
        data = request.get_json()
        
        # Log doctor review
        logger.info(f"Doctor Review - Report: {data.get('report_id')}, Status: {data.get('approval_status')}")
        
        return jsonify({
            "success": True,
            "report_id": data.get('report_id'),
            "status": data.get('approval_status'),
            "timestamp": datetime.now().isoformat(),
            "message": "Review recorded successfully"
        }), 200
    
    except Exception as e:
        logger.error(f"Error in /api/doctor-review: {str(e)}", exc_info=True)
        return jsonify({
            "error": str(e),
            "success": False
        }), 500


@app.route('/api/patient-feedback', methods=['POST'])
def patient_feedback():
    """
    Collect feedback from patients about generated summaries
    
    Request body:
    {
        "report_id": "R123",
        "clarity_rating": 4,  # 1-5
        "usefulness_rating": 4,
        "understanding_improved": true,
        "comments": "Was very helpful"
    }
    """
    try:
        data = request.get_json()
        
        logger.info(f"Patient Feedback - Report: {data.get('report_id')}, Clarity: {data.get('clarity_rating')}")
        
        return jsonify({
            "success": True,
            "report_id": data.get('report_id'),
            "feedback_recorded": True,
            "timestamp": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Error in /api/patient-feedback: {str(e)}", exc_info=True)
        return jsonify({
            "error": str(e),
            "success": False
        }), 500


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found", "success": False}), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({"error": "Internal server error", "success": False}), 500


# ==================== MAIN ====================

if __name__ == '__main__':
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        logger.warning("OPENAI_API_KEY not set. Some features will not work.")
    
    # Run server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=os.getenv('FLASK_ENV') == 'development'
    )
