"""Orchestrator for the clinical note generation pipeline."""

import time
import uuid
from typing import Dict, Any
from app.models.schemas import (
    NoteGenerationRequest,
    NoteGenerationResponse,
    ExtractedFacts,
)
from app.services.extraction import FactExtractor
from app.services.templates import NoteTemplateEngine
from app.services.llm_client import ClaudeLLMClient
from app.utils.audit import AuditLogger


class NoteOrchestrator:
    """
    Orchestrates the complete clinical note generation pipeline.

    Pipeline Steps:
    1. Clean and validate input (handled by Pydantic)
    2. Extract facts using rule-based extraction
    3. Fill deterministic template
    4. Improve clarity using LLM (no new data)
    5. Log audit trail
    """

    def __init__(
        self,
        use_llm_clarity: bool = True,
        audit_logger: AuditLogger = None,
    ):
        """
        Initialize the orchestrator.

        Args:
            use_llm_clarity: Whether to use LLM for clarity improvement
            audit_logger: Audit logger instance (optional)
        """
        self.fact_extractor = FactExtractor()
        self.template_engine = NoteTemplateEngine()
        self.use_llm_clarity = use_llm_clarity
        self.audit_logger = audit_logger

        # Initialize LLM client only if needed
        self.llm_client = None
        if use_llm_clarity:
            try:
                self.llm_client = ClaudeLLMClient()
            except Exception as e:
                print(f"Warning: LLM client initialization failed: {e}")
                print("Continuing without LLM clarity improvement")
                self.use_llm_clarity = False

    def generate_note(self, request: NoteGenerationRequest) -> NoteGenerationResponse:
        """
        Generate a clinical note from a transcript.

        Args:
            request: Validated note generation request

        Returns:
            NoteGenerationResponse with generated note and metadata
        """
        start_time = time.time()
        session_id = str(uuid.uuid4())

        try:
            # Step 1: Extract facts using rule-based methods
            extracted_facts = self.fact_extractor.extract(request.transcript)

            # Step 2: Generate note from template
            raw_note = self.template_engine.generate(
                facts=extracted_facts, template_type=request.template_type
            )

            # Step 3: Optionally improve clarity with LLM (no new data)
            final_note = raw_note
            llm_used = False

            if self.use_llm_clarity and self.llm_client:
                try:
                    final_note = self.llm_client.improve_clarity(raw_note)
                    llm_used = True
                except Exception as e:
                    print(f"LLM clarity improvement failed: {e}")
                    # Fall back to raw note
                    final_note = raw_note

            # Build response
            processing_time = (time.time() - start_time) * 1000  # Convert to ms

            response = NoteGenerationResponse(
                success=True,
                note_text=final_note,
                template_type=request.template_type,
                extracted_facts=extracted_facts,
                metadata={
                    "processing_time_ms": processing_time,
                    "llm_clarity_used": llm_used,
                    "session_id": session_id,
                    "template_type": request.template_type.value,
                },
            )

            # Log audit trail (no PHI)
            if self.audit_logger:
                self.audit_logger.log_generation(
                    session_id=session_id,
                    template_type=request.template_type.value,
                    success=True,
                    processing_time_ms=processing_time,
                )

            return response

        except Exception as e:
            # Log failure
            processing_time = (time.time() - start_time) * 1000

            if self.audit_logger:
                self.audit_logger.log_generation(
                    session_id=session_id,
                    template_type=request.template_type.value,
                    success=False,
                    error=str(e),
                    processing_time_ms=processing_time,
                )

            # Return error response
            return NoteGenerationResponse(
                success=False,
                note_text="",
                template_type=request.template_type,
                extracted_facts=ExtractedFacts(),
                metadata={
                    "processing_time_ms": processing_time,
                    "session_id": session_id,
                    "error": str(e),
                },
                error=str(e),
            )

    def health_check(self) -> Dict[str, Any]:
        """
        Check health of all pipeline components.

        Returns:
            Dictionary with health status of each component
        """
        health = {
            "fact_extractor": "ok",
            "template_engine": "ok",
            "llm_client": "disabled",
        }

        # Check LLM client if enabled
        if self.use_llm_clarity and self.llm_client:
            try:
                llm_health = self.llm_client.health_check()
                health["llm_client"] = llm_health["status"]
            except Exception as e:
                health["llm_client"] = f"error: {str(e)}"

        return health
