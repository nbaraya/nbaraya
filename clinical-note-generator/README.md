# Clinical Note Generator (v0)

A HIPAA-safe AI clinical note generator with **no PHI in examples or processing pipeline**.

## Features

- **FastAPI Backend**: Single endpoint `/generate_note` for clinical note generation
- **Rule-Based Extraction**: Extracts key clinical facts using deterministic patterns
- **Deterministic Templates**: H&P (History & Physical) and Progress Note formats
- **LLM Clarity Enhancement**: Uses Claude via AWS Bedrock to improve readability (no new data)
- **Audit Logging**: Tracks operations without storing PHI
- **HIPAA-Safe Design**: No PHI in examples, configurable for secure deployment

## Architecture

```
┌─────────────────┐
│  FastAPI Input  │
│  /generate_note │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Input Validation│ (Pydantic schemas)
│  Clean & Check  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Fact Extraction │ (Rule-based patterns)
│  Symptoms, Meds │
│  Vitals, etc.   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Template Engine │ (Deterministic)
│  H&P / Progress │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  LLM Clarity    │ (Claude/Bedrock)
│ No New Data     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Audit Logger    │ (No PHI)
│  Return JSON    │
└─────────────────┘
```

## Project Structure

```
clinical-note-generator/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── extraction.py       # Rule-based fact extraction
│   │   ├── templates.py        # Note templates
│   │   ├── llm_client.py       # Claude/Bedrock client
│   │   └── orchestrator.py     # Pipeline orchestrator
│   └── utils/
│       ├── __init__.py
│       └── audit.py            # Audit logging
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup

### Prerequisites

- Python 3.9+
- AWS Account with Bedrock access (for LLM features)
- AWS credentials configured

### Installation

1. Clone the repository:
```bash
cd clinical-note-generator
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your AWS credentials
```

### Configuration (.env)

```bash
# AWS Bedrock Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0

# LLM Parameters
LLM_MAX_TOKENS=2000
LLM_TEMPERATURE=0.3

# Application Settings
APP_NAME=Clinical Note Generator
APP_VERSION=0.1.0
DEBUG=false

# Audit Logging
AUDIT_LOG_ENABLED=true
AUDIT_LOG_PATH=audit_logs
```

## Running the Application

### Development Mode

```bash
# From project root
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or:

```bash
# Run directly
cd clinical-note-generator
python app/main.py
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Usage

### Example Request

```bash
curl -X POST "http://localhost:8000/generate_note" \
  -H "Content-Type: application/json" \
  -d '{
    "transcript": "Patient presents with persistent cough for 3 weeks. Reports mild fever and fatigue. No shortness of breath. Current medications: lisinopril 10mg daily. Allergies: penicillin. Vitals: temp 99.5F, BP 128/82, HR 76. Assessment: likely upper respiratory infection. Plan: prescribe azithromycin, rest, fluids, follow up in 1 week.",
    "template_type": "hp"
  }'
```

### Example Response

```json
{
  "success": true,
  "note_text": "HISTORY AND PHYSICAL EXAMINATION\n==================================================\n\nCHIEF COMPLAINT:\nNot documented\n\nHISTORY OF PRESENT ILLNESS:\nAssociated symptoms include cough, fever, fatigue. Duration: 3 weeks. Severity is described as mild.\n\n...",
  "template_type": "hp",
  "extracted_facts": {
    "chief_complaint": null,
    "symptoms": ["cough", "fever", "fatigue"],
    "duration": "3 weeks",
    "severity": "mild",
    "medications": ["lisinopril 10mg daily"],
    "allergies": ["penicillin"],
    "vital_signs": {
      "temperature": "99.5",
      "blood_pressure": "128/82",
      "heart_rate": "76"
    },
    "assessment": "likely upper respiratory infection",
    "plan": ["prescribe azithromycin, rest, fluids, follow up in 1 week"]
  },
  "metadata": {
    "processing_time_ms": 1234.56,
    "llm_clarity_used": true,
    "session_id": "abc123-def456",
    "template_type": "hp"
  },
  "generated_at": "2025-12-07T10:30:00.000Z"
}
```

### Template Types

- **`hp`**: History & Physical examination note
- **`progress`**: Progress note (SOAP format)

## API Endpoints

### POST /generate_note

Generate a clinical note from a transcript.

**Request Body:**
```json
{
  "transcript": "string (10-50000 chars, no PHI)",
  "template_type": "hp | progress",
  "metadata": {} // optional, no PHI
}
```

**Response:**
```json
{
  "success": true,
  "note_text": "string",
  "template_type": "hp",
  "extracted_facts": {...},
  "metadata": {...},
  "generated_at": "ISO timestamp"
}
```

### GET /health

Health check endpoint.

### GET /audit/recent

Retrieve recent audit logs (no PHI).

**Query Parameters:**
- `limit`: Number of logs to return (default: 50)

## HIPAA Compliance Notes

This is a **v0 implementation** for demonstration purposes. For production HIPAA compliance:

1. **Deploy in HIPAA-compliant infrastructure** (AWS HIPAA-eligible services)
2. **Enable encryption**: At rest and in transit (TLS/SSL)
3. **Implement access controls**: Authentication, authorization, MFA
4. **Audit logging**: Comprehensive logging with retention policies
5. **BAA with AWS**: Ensure Business Associate Agreement is in place
6. **PHI sanitization**: Implement robust PHI detection and removal
7. **Secure configuration**: Environment variables, secrets management
8. **Regular audits**: Security assessments and penetration testing

## Development

### Running Tests

```bash
pytest
```

### Code Structure

- **`app/models/`**: Pydantic schemas for validation
- **`app/services/extraction.py`**: Rule-based fact extraction
- **`app/services/templates.py`**: Deterministic note templates
- **`app/services/llm_client.py`**: Claude/Bedrock integration
- **`app/services/orchestrator.py`**: Pipeline coordinator
- **`app/utils/audit.py`**: Audit logging (no PHI)

## Limitations (v0)

- Basic rule-based extraction (no ML models)
- Limited template customization
- Simple PHI detection in metadata
- No user authentication
- No persistent storage
- LLM clarity is optional fallback

## Future Enhancements

- [ ] Advanced NLP for fact extraction
- [ ] Additional note templates
- [ ] User authentication and authorization
- [ ] Database integration for note storage
- [ ] More sophisticated PHI detection
- [ ] Template customization interface
- [ ] Batch processing support
- [ ] Export to EHR formats (HL7, FHIR)

## License

Proprietary - For demonstration purposes only

## Support

For issues or questions, please contact the development team.
