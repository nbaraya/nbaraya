"""Main FastAPI application for clinical note generation."""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.config import settings
from app.models import NoteGenerationRequest, NoteGenerationResponse
from app.services import NoteOrchestrator
from app.utils import AuditLogger


# Global instances
orchestrator: NoteOrchestrator = None
audit_logger: AuditLogger = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup/shutdown events."""
    # Startup
    global orchestrator, audit_logger

    print("Initializing Clinical Note Generator...")

    # Initialize audit logger
    audit_logger = AuditLogger()

    # Initialize orchestrator
    orchestrator = NoteOrchestrator(
        use_llm_clarity=True,  # Enable LLM clarity improvement
        audit_logger=audit_logger,
    )

    print("Clinical Note Generator initialized successfully!")

    yield

    # Shutdown
    print("Shutting down Clinical Note Generator...")


# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="HIPAA-safe AI clinical note generator with no PHI in processing",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "endpoints": {
            "generate_note": "/generate_note",
            "health": "/health",
        },
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check orchestrator health
        orchestrator_health = orchestrator.health_check()

        return {
            "status": "healthy",
            "version": settings.app_version,
            "components": orchestrator_health,
        }
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "error": str(e),
            },
        )


@app.post("/generate_note", response_model=NoteGenerationResponse)
async def generate_note(request: NoteGenerationRequest):
    """
    Generate a clinical note from a transcript.

    This endpoint:
    1. Validates input (no PHI detection)
    2. Extracts facts using rule-based methods
    3. Fills a deterministic template
    4. Optionally improves clarity with LLM (no new data)
    5. Returns structured note + metadata

    Args:
        request: Note generation request with transcript and template type

    Returns:
        Generated clinical note with extracted facts and metadata

    Raises:
        HTTPException: If generation fails
    """
    try:
        # Generate note using orchestrator
        response = orchestrator.generate_note(request)

        if not response.success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=response.error or "Note generation failed",
            )

        return response

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@app.get("/audit/recent")
async def get_recent_audit_logs(limit: int = 50):
    """
    Retrieve recent audit logs (no PHI).

    Args:
        limit: Maximum number of logs to return

    Returns:
        List of recent audit log entries
    """
    try:
        logs = audit_logger.get_logs(limit=limit)
        return {"count": len(logs), "logs": logs}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve audit logs: {str(e)}",
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )
