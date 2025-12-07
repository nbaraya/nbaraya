"""Data models and schemas for the clinical note generator."""

from .schemas import (
    NoteGenerationRequest,
    NoteGenerationResponse,
    TemplateType,
    ExtractedFacts,
)

__all__ = [
    "NoteGenerationRequest",
    "NoteGenerationResponse",
    "TemplateType",
    "ExtractedFacts",
]
