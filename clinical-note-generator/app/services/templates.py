"""Deterministic clinical note templates."""

from typing import Dict, Any
from app.models.schemas import ExtractedFacts, TemplateType


class NoteTemplateEngine:
    """Generates clinical notes from structured facts using deterministic templates."""

    def generate(self, facts: ExtractedFacts, template_type: TemplateType) -> str:
        """
        Generate a clinical note from extracted facts.

        Args:
            facts: Structured facts extracted from transcript
            template_type: Type of template to use

        Returns:
            Formatted clinical note as plain text
        """
        if template_type == TemplateType.HP:
            return self._generate_hp_note(facts)
        elif template_type == TemplateType.PROGRESS:
            return self._generate_progress_note(facts)
        else:
            raise ValueError(f"Unknown template type: {template_type}")

    def _generate_hp_note(self, facts: ExtractedFacts) -> str:
        """Generate a History & Physical note."""
        sections = []

        # Header
        sections.append("HISTORY AND PHYSICAL EXAMINATION")
        sections.append("=" * 50)
        sections.append("")

        # Chief Complaint
        sections.append("CHIEF COMPLAINT:")
        cc = facts.chief_complaint or "Not documented"
        sections.append(cc)
        sections.append("")

        # History of Present Illness
        sections.append("HISTORY OF PRESENT ILLNESS:")
        hpi = self._format_hpi(facts)
        sections.append(hpi)
        sections.append("")

        # Current Medications
        sections.append("CURRENT MEDICATIONS:")
        if facts.medications:
            for i, med in enumerate(facts.medications, 1):
                sections.append(f"{i}. {med}")
        else:
            sections.append("None documented")
        sections.append("")

        # Allergies
        sections.append("ALLERGIES:")
        if facts.allergies:
            sections.append(", ".join(facts.allergies))
        else:
            sections.append("NKDA")
        sections.append("")

        # Vital Signs
        sections.append("VITAL SIGNS:")
        if facts.vital_signs:
            for vital, value in facts.vital_signs.items():
                sections.append(f"  {vital.replace('_', ' ').title()}: {value}")
        else:
            sections.append("Not documented")
        sections.append("")

        # Assessment
        sections.append("ASSESSMENT:")
        assessment = facts.assessment or "Pending clinical evaluation"
        sections.append(assessment)
        sections.append("")

        # Plan
        sections.append("PLAN:")
        if facts.plan:
            for i, item in enumerate(facts.plan, 1):
                sections.append(f"{i}. {item}")
        else:
            sections.append("To be determined")
        sections.append("")

        return "\n".join(sections)

    def _generate_progress_note(self, facts: ExtractedFacts) -> str:
        """Generate a Progress Note (SOAP format)."""
        sections = []

        # Header
        sections.append("PROGRESS NOTE")
        sections.append("=" * 50)
        sections.append("")

        # Subjective
        sections.append("SUBJECTIVE:")
        subjective = self._format_subjective(facts)
        sections.append(subjective)
        sections.append("")

        # Objective
        sections.append("OBJECTIVE:")

        # Vital Signs
        if facts.vital_signs:
            sections.append("Vital Signs:")
            for vital, value in facts.vital_signs.items():
                sections.append(f"  {vital.replace('_', ' ').title()}: {value}")
        else:
            sections.append("Vital signs: Not documented")
        sections.append("")

        # Assessment
        sections.append("ASSESSMENT:")
        assessment = facts.assessment or "Condition being monitored"
        sections.append(assessment)
        sections.append("")

        # Plan
        sections.append("PLAN:")
        if facts.plan:
            for i, item in enumerate(facts.plan, 1):
                sections.append(f"{i}. {item}")
        else:
            sections.append("1. Continue current management")
            sections.append("2. Follow-up as scheduled")
        sections.append("")

        return "\n".join(sections)

    def _format_hpi(self, facts: ExtractedFacts) -> str:
        """Format History of Present Illness from facts."""
        parts = []

        # Chief complaint
        if facts.chief_complaint:
            parts.append(f"Patient presents with {facts.chief_complaint}.")

        # Symptoms
        if facts.symptoms:
            symptoms_str = ", ".join(facts.symptoms)
            parts.append(f"Associated symptoms include {symptoms_str}.")

        # Duration
        if facts.duration:
            parts.append(f"Duration: {facts.duration}.")

        # Severity
        if facts.severity:
            parts.append(f"Severity is described as {facts.severity}.")

        if not parts:
            return "Patient history not fully documented in transcript."

        return " ".join(parts)

    def _format_subjective(self, facts: ExtractedFacts) -> str:
        """Format subjective section for progress note."""
        parts = []

        if facts.chief_complaint:
            parts.append(f"Patient reports {facts.chief_complaint}.")

        if facts.symptoms:
            symptoms_str = ", ".join(facts.symptoms)
            parts.append(f"Current symptoms: {symptoms_str}.")

        if facts.severity:
            parts.append(f"Severity: {facts.severity}.")

        if facts.medications:
            parts.append(
                f"Current medications: {', '.join(facts.medications[:3])}{'...' if len(facts.medications) > 3 else ''}."
            )

        if not parts:
            return "Patient subjective information not fully documented."

        return " ".join(parts)
