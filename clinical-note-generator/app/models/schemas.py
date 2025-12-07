"""Pydantic schemas for request/response validation."""

from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
from datetime import datetime


class TemplateType(str, Enum):
    """Supported clinical note template types."""

    HP = "hp"  # History & Physical
    PROGRESS = "progress"  # Progress Note


class NoteGenerationRequest(BaseModel):
    """Request schema for note generation endpoint."""

    transcript: str = Field(
        ...,
        min_length=10,
        max_length=50000,
        description="Clinical encounter transcript (de-identified, no PHI)",
    )
    template_type: TemplateType = Field(
        ..., description="Type of clinical note template to use"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default=None, description="Optional metadata (no PHI allowed)"
    )

    @validator("transcript")
    def clean_transcript(cls, v):
        """Basic cleaning and validation of transcript."""
        if not v or not v.strip():
            raise ValueError("Transcript cannot be empty or whitespace only")
        # Strip excessive whitespace
        return " ".join(v.split())

    @validator("metadata")
    def validate_metadata(cls, v):
        """Ensure metadata doesn't contain obvious PHI markers."""
        if v is None:
            return v

        # Basic PHI detection (simple keywords - real implementation would be more robust)
        phi_keywords = ["ssn", "social_security", "mrn", "medical_record_number"]
        for key in v.keys():
            if any(keyword in key.lower() for keyword in phi_keywords):
                raise ValueError(f"Metadata key '{key}' may contain PHI")

        return v


class ExtractedFacts(BaseModel):
    """Structured facts extracted from transcript."""

    chief_complaint: Optional[str] = None
    symptoms: List[str] = Field(default_factory=list)
    duration: Optional[str] = None
    severity: Optional[str] = None
    medications: List[str] = Field(default_factory=list)
    allergies: List[str] = Field(default_factory=list)
    vital_signs: Dict[str, str] = Field(default_factory=dict)
    assessment: Optional[str] = None
    plan: List[str] = Field(default_factory=list)
    additional_info: Dict[str, Any] = Field(default_factory=dict)


class NoteGenerationResponse(BaseModel):
    """Response schema for note generation endpoint."""

    success: bool
    note_text: str = Field(..., description="Generated clinical note in plain text")
    template_type: TemplateType
    extracted_facts: ExtractedFacts
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Processing metadata"
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    error: Optional[str] = None


class AuditLogEntry(BaseModel):
    """Schema for audit log entries (no PHI)."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    action: str
    template_type: Optional[str] = None
    success: bool
    error: Optional[str] = None
    processing_time_ms: Optional[float] = None
    session_id: str = Field(..., description="Random session identifier, not PHI")
