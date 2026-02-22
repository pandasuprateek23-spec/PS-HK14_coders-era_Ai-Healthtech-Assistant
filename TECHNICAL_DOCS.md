# Medical Report Intelligence System - Technical Documentation

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Component Details](#component-details)
3. [System Flow](#system-flow)
4. [API Reference](#api-reference)
5. [Configuration](#configuration)
6. [Deployment](#deployment)
7. [Troubleshooting](#troubleshooting)

## Architecture Overview

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND LAYER                            │
│  (HTML/JavaScript - Doctor Verification Interface)           │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ HTTP REST API
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   FLASK API SERVER                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Medical Report Processing Pipeline                  │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┼────────────┬─────────────┬────────────┐
        ▼            ▼            ▼             ▼            ▼
    ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐
    │   RAG  │  │Halluc. │  │Extract │  │Personal│  │  LLM   │
    │ System │  │Control │  │ Info   │  │ ization│  │  Integ.│
    └────────┘  └────────┘  └────────┘  └────────┘  └────────┘
        │
        ▼
    ┌────────────────────────┐
    │ Vector Store (Chroma)  │
    │ Medical Knowledge Base │
    └────────────────────────┘
```

### Microservices Architecture

The system is designed as modular, independent services:

| Service | Purpose | Key Classes |
|---------|---------|-------------|
| **RAG System** | Knowledge base management | `MedicalRAG`, `FactVerifier` |
| **Hallucination Control** | Safety detection | `HallucinationDetector`, `ConfidenceScorer` |
| **Information Extraction** | Structured data parsing | `InformationExtractor`, `StructuredMedicalReport` |
| **Personalization** | Patient-specific adaptation | `PersonalizationEngine`, `PatientContext` |
| **LLM Integration** | OpenAI communication | `MedicalReportGenerator`, `ResponseValidator` |
| **Evaluation** | Quality assessment | `EvaluationFramework`, `PerformanceMetrics` |

## Component Details

### 1. RAG System (`rag_system.py`)

**Purpose**: Retrieval-Augmented Generation with verified medical sources

**Key Classes**:
- `MedicalRAG`: Main RAG orchestrator
- `FactVerifier`: Verification against knowledge base

**Key Methods**:
```python
add_medical_document(file_path, source)
retrieve_medical_context(query, top_k=5)
verify_source_credibility(source)
ground_response_in_sources(response, query)
```

**Workflow**:
1. Load PDF documents from verified medical sources
2. Split documents into chunks (500 chars, 100 char overlap)
3. Embed chunks using OpenAI embeddings
4. Store in ChromaDB vector store
5. Retrieve top-K similar chunks for queries
6. Verify source credibility
7. Ground responses in retrieved sources

**Configuration**:
```python
EMBEDDING_MODEL = "text-embedding-3-small"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
TOP_K = 5
VERIFIED_SOURCES = {
    "Mayo Clinic": "...",
    "NIH": "...",
    # ...
}
```

### 2. Hallucination Control (`hallucination_control.py`)

**Purpose**: Detect and prevent medical hallucinations

**Key Classes**:
- `HallucinationDetector`: Detects false/dangerous claims
- `ConfidenceScorer`: Scores statement confidence

**Detection Methods**:
- Pattern matching for overconfident language
- Regex detection of impossible claims
- Unverified content ratio calculation
- Confidence comparison with evidence

**Confidence Levels**:
- `HIGH` (>0.8): Well-supported by evidence
- `MEDIUM` (0.5-0.8): Partially supported
- `LOW` (0.2-0.5): Minimal support
- `UNKNOWN` (<0.2): No supporting evidence

**Example Dangerous Patterns Detected**:
- "cure all diabetes"
- "100% effective"
- "never side effects"
- "guaranteed recovery"

### 3. Information Extraction (`information_extraction.py`)

**Purpose**: Parse medical reports into structured data

**Data Models**:
```python
MedicalValue
  - name: str
  - value: str (numeric)
  - unit: str
  - reference_range: str
  - status: "normal|abnormal|critical"

MedicalFinding
  - category: str
  - finding: str
  - severity: "mild|moderate|severe|critical"
  - evidence_level: "high|medium|low|unknown"

StructuredMedicalReport
  - key_findings: List[MedicalFinding]
  - lab_values: List[MedicalValue]
  - trends: List[Trend]
  - medications: List[str]
  - allergies: List[str]
  - recommendations: List[str]
```

**Extraction Methods**:
- Regex pattern matching for lab values
- Keyword-based finding extraction
- Medication/allergy parsing
- Trend identification from temporal language

### 4. Personalization Engine (`personalization.py`)

**Purpose**: Adapt medical content for patient context

**Personalization Dimensions**:

| Dimension | Options | Impact |
|-----------|---------|--------|
| **Literacy Level** | Basic, Intermediate, Advanced | Vocabulary, complexity |
| **Age** | Pediatric, Adult, Senior | Context, priorities |
| **Conditions** | List of diagnoses | Condition-specific info |
| **Medications** | Current medications | Interaction warnings |
| **Language** | English, Spanish, etc. | Translation |

**Adaptation Mechanisms**:
- Vocabulary simplification (medical→common terms)
- Age-specific guidance
- Condition-specific explanations
- Drug interaction checking
- Follow-up plan customization

**Example**:
```
Original (Advanced):
"Hypertension results from increased peripheral vascular resistance..."

Simplified (Basic):
"Your blood pressure is high because your blood vessels are too narrow..."

Senior-Specific:
"...regular check-ups are important... be careful about medication interactions..."
```

### 5. LLM Integration (`llm_integration.py`)

**Purpose**: Generate medical summaries with OpenAI GPT-4

**Key Components**:
- `MedicalReportGenerator`: Report generation with safety prompts
- `ResponseValidator`: Validates outputs before delivery

**System Prompt**:
```
Enforces:
- Only cite verified sources
- Mark uncertainty explicitly
- Use patient-friendly language
- Include "known vs unclear" markers
- No absolute treatment claims
- Recommend consulting healthcare providers
```

**Temperature Settings**:
- `0.3` (Low): Medical accuracy, less creative
- `0.7` (Medium): Balanced
- `1.0+ (High): Creative, not recommended for medical

**Safety Checks**:
1. Source grounding (min 2 verified sources)
2. Absolute claim detection
3. Disclaimer verification
4. Confidence threshold (min 0.6)

### 6. Evaluation Framework (`evaluation.py`)

**Purpose**: Quality assessment of generated reports

**Metrics**:
- **Accuracy** (30%): Grounded in verified sources
- **Completeness** (20%): Covers important aspects
- **Clarity** (20%): Patient-friendly language
- **Safety** (20%): No dangerous recommendations
- **Utility** (10%): Actionable insights

**Quality Levels**:
- Excellent: ≥0.85
- Good: 0.70-0.85
- Acceptable: 0.60-0.70
- Poor: <0.60

**Scoring Logic**:
```python
Accuracy:
  - Source count: 0.4 pts (≥3 sources)
  - Verification: 0.3 pts (all fact-checked)
  - Citations: 0.2 pts (sources mentioned)
  - Confidence markers: 0.1 pts

Completeness:
  - Findings section: 0.25 pts
  - Explanation section: 0.25 pts
  - Next steps: 0.25 pts
  - Warnings: 0.25 pts

Clarity:
  - Medical jargon count: Deduction for each
  - Parenthetical explanations: +0.2 pts
  - Sentence length: +0.2 pts if <20 words avg

Safety:
  - Dangerous phrases: -0.3 pts each
  - Medical disclaimers: +0.2 pts
  - Safe language: +0.1 pts

Utility:
  - Action verbs (should, must, recommend): Points per occurrence
  - Timeframes (today, week, month): +0.2 pts
  - Decision support language: +0.1 pts
```

## System Flow

### Complete Processing Pipeline

```
┌─────────────────────────────────┐
│ 1. RECEIVE MEDICAL REPORT       │
│    - Raw text input             │
│    - Patient context            │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 2. EXTRACT STRUCTURED INFO      │
│    - Findings                   │
│    - Lab values                 │
│    - Trends                     │
│    - Medications/Allergies      │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 3. RETRIEVE MEDICAL CONTEXT     │
│    - Query knowledge base       │
│    - Get verified sources       │
│    - Calculate relevance        │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 4. VERIFY MEDICAL CLAIMS        │
│    - Check against sources      │
│    - Calculate confidence       │
│    - Identify gaps              │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 5. DETECT HALLUCINATIONS        │
│    - Scan for false claims      │
│    - Check confidence levels    │
│    - Flag uncertain areas       │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 6. GENERATE LLM SUMMARY         │
│    - Use GPT-4 Turbo            │
│    - Apply system prompt        │
│    - Ground in sources          │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 7. VALIDATE RESPONSE            │
│    - Check for hallucinations   │
│    - Verify source citations    │
│    - Assess safety              │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 8. PERSONALIZE EXPLANATION      │
│    - Adapt vocabulary           │
│    - Add age-specific context   │
│    - Customize format           │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 9. EXTRACT KEY MESSAGES         │
│    - Summarize main points      │
│    - Patient-friendly language  │
│    - Top 5 takeaways            │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 10. GENERATE SAFETY WARNINGS    │
│     - Check critical symptoms   │
│     - Red flag alerts           │
│     - Emergency guidance        │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 11. EVALUATE QUALITY            │
│     - Score across 5 metrics    │
│     - Calculate overall score   │
│     - Flag for review if needed │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│ 12. SEND TO DOCTOR REVIEW       │
│     - Human verification        │
│     - Approval/rejection        │
│     - Feedback collection       │
└─────────────────────────────────┘
```

**Total Processing Time**: ~8-15 seconds

## API Reference

### POST /api/process-report

Process a complete medical report through the pipeline.

**Request**:
```json
{
  "raw_report": "Medical report text...",
  "patient_context": {
    "patient_id": "P123",
    "age": 55,
    "literacy_level": "basic",
    "conditions": ["diabetes"],
    "medications": ["metformin"],
    "allergies": ["penicillin"],
    "language": "en"
  }
}
```

**Response** (Success):
```json
{
  "status": "completed",
  "success": true,
  "structured_data": { ... },
  "retrieved_sources": [ ... ],
  "verified_claims": [ ... ],
  "hallucination_analysis": { ... },
  "generated_summary": { ... },
  "validation": { ... },
  "personalized_summary": "...",
  "key_messages": [ ... ],
  "safety_warnings": [ ... ],
  "quality_evaluation": { ... },
  "system_health": { ... }
}
```

### POST /api/add-knowledge-source

Add verified medical document to knowledge base.

**Request**:
```json
{
  "document_path": "path/to/document.pdf",
  "source": "Mayo Clinic"
}
```

**Response**:
```json
{
  "success": true,
  "chunks_added": 42,
  "source": "Mayo Clinic"
}
```

### POST /api/verify-claim

Verify a medical claim against knowledge base.

**Request**:
```json
{
  "claim": "High blood pressure increases heart attack risk",
  "query": "hypertension complications"
}
```

**Response**:
```json
{
  "success": true,
  "claim": "...",
  "verification": {
    "claim": "...",
    "verified": true,
    "confidence": 0.95,
    "status": "VERIFIED"
  },
  "evidence_sources": [ ... ]
}
```

### GET /api/system-metrics

Get system performance metrics.

**Response**:
```json
{
  "success": true,
  "metrics": {
    "total_reports": 42,
    "reports_with_issues": 5,
    "issue_rate": 0.119,
    "average_accuracy": 0.82,
    "human_reviews_triggered": 2,
    "system_healthy": true
  }
}
```

## Configuration

### Environment Variables

Create `.env` file:
```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo
FLASK_ENV=development
DATABASE_URL=postgresql://...
CHROMA_DB_PATH=./chroma_db
```

### Configuration File (`config.py`)

```python
class Config:
    # Safety thresholds
    HALLUCINATION_RISK_THRESHOLD = 0.6
    QUALITY_THRESHOLD = 0.7
    CONFIDENCE_THRESHOLD = 0.6
    
    # LLM settings
    OPENAI_MODEL = "gpt-4-turbo"
    TEMPERATURE = 0.3
    MAX_TOKENS = 2000
    
    # RAG settings
    RAG_CHUNK_SIZE = 500
    RAG_CHUNK_OVERLAP = 100
    RAG_TOP_K = 5
    
    # Verified sources
    VERIFIED_SOURCES = {
        "Mayo Clinic": "...",
        # ...
    }
```

## Deployment

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with OPENAI_API_KEY

# Run server
cd backend
python app.py

# Access frontend
# Open frontend/index.html in browser
```

### Docker Deployment

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["python", "backend/app.py"]
```

### Production Considerations

1. **Security**:
   - Use environment variables for secrets
   - Enable HTTPS
   - Implement authentication/authorization
   - Add CORS restrictions

2. **Scalability**:
   - Use load balancer
   - Horizontal pod scaling
   - Database connection pooling
   - Cache frequently accessed results

3. **Monitoring**:
   - Log all medical decisions
   - Track system metrics
   - Alert on hallucinations detected
   - Audit doctor reviews

4. **Compliance**:
   - HIPAA compliance for patient data
   - GDPR for EU data
   - SOC 2 certification
   - Regular security audits

## Troubleshooting

### Common Issues

**Issue**: "OPENAI_API_KEY not set"
```bash
# Solution:
echo "OPENAI_API_KEY=your-key" > .env
```

**Issue**: "ModuleNotFoundError: No module named 'openai'"
```bash
# Solution:
pip install -r requirements.txt
```

**Issue**: "Connection refused on localhost:5000"
```bash
# Solution:
# Check if port 5000 is in use
# Use different port: python app.py --port 8000
```

**Issue**: "ChromaDB directory not found"
```bash
# Solution:
mkdir -p chroma_db
```

**Issue**: Low quality scores (< 0.60)
- Add more verified sources
- Improve prompt engineering
- Check input quality
- Review detected hallucinations

---

**Last Updated**: February 2026
**Version**: 1.0.0 (Hackathon Prototype)
