# Quick Start Guide

Get the Clinical Note Generator running in 5 minutes.

## 1. Setup (One Time)

```bash
# Navigate to project
cd clinical-note-generator

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment (optional for basic testing)
cp .env.example .env
# Edit .env with your AWS credentials if you want LLM features
```

## 2. Run the Server

### Option A: Using the startup script (Recommended)
```bash
./run.sh
```

### Option B: Manual start
```bash
source venv/bin/activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## 3. Test It

### Option A: Use the test script
```bash
# In a new terminal
python test_example.py
```

### Option B: Manual API test
```bash
curl -X POST "http://localhost:8000/generate_note" \
  -H "Content-Type: application/json" \
  -d '{
    "transcript": "Patient presents with cough for 2 weeks. Mild fever. No SOB. Vitals: temp 99F, BP 120/80, HR 72. Assessment: URI. Plan: rest, fluids, follow up in 1 week.",
    "template_type": "hp"
  }'
```

### Option C: Interactive API docs
Visit: `http://localhost:8000/docs`

## 4. What You Can Do

- **Generate H&P Notes**: Use `"template_type": "hp"`
- **Generate Progress Notes**: Use `"template_type": "progress"`
- **Check Health**: `GET http://localhost:8000/health`
- **View Audit Logs**: `GET http://localhost:8000/audit/recent`

## Project Structure

```
clinical-note-generator/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Settings
│   ├── models/              # Pydantic schemas
│   ├── services/            # Core logic
│   │   ├── extraction.py    # Fact extraction
│   │   ├── templates.py     # Note templates
│   │   ├── llm_client.py    # Claude/Bedrock
│   │   └── orchestrator.py  # Pipeline
│   └── utils/
│       └── audit.py         # Audit logging
├── requirements.txt
├── test_example.py          # Test script
└── run.sh                   # Startup script
```

## Notes

- **No LLM?** The app works without AWS credentials. It just won't use LLM for clarity improvement.
- **Testing?** All examples use synthetic data with NO PHI.
- **HIPAA?** This is v0 for demonstration. See README.md for production requirements.

## Troubleshooting

**Port already in use?**
```bash
# Change port in run.sh or use:
python -m uvicorn app.main:app --port 8001
```

**Import errors?**
```bash
# Make sure you're in the venv
source venv/bin/activate
pip install -r requirements.txt
```

**AWS/Bedrock errors?**
- The app will still work, just without LLM clarity
- Check your .env file has correct AWS credentials
- Ensure Bedrock is enabled in your AWS region

## Next Steps

See [README.md](README.md) for:
- Detailed architecture
- API documentation
- HIPAA compliance notes
- Production deployment guidelines
