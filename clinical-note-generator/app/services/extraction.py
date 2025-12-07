"""Rule-based fact extraction from clinical transcripts."""

import re
from typing import List, Dict, Any, Optional
from app.models.schemas import ExtractedFacts


class FactExtractor:
    """Extracts structured facts from clinical transcripts using rule-based methods."""

    def __init__(self):
        """Initialize the fact extractor with extraction patterns."""
        self.symptom_keywords = [
            "pain",
            "ache",
            "fever",
            "cough",
            "nausea",
            "vomiting",
            "diarrhea",
            "fatigue",
            "headache",
            "dizziness",
            "shortness of breath",
            "sob",
            "chest pain",
            "abdominal pain",
            "rash",
            "swelling",
        ]

        self.severity_keywords = {
            "mild": ["mild", "slight", "minor", "little"],
            "moderate": ["moderate", "medium"],
            "severe": ["severe", "intense", "extreme", "unbearable", "worst"],
        }

        self.duration_patterns = [
            r"(\d+)\s*(day|days|week|weeks|month|months|year|years)",
            r"(since|for)\s+(\w+\s+\w+)",
        ]

        self.vital_signs_patterns = {
            "temperature": r"temp(?:erature)?\s*:?\s*(\d+\.?\d*)\s*(?:f|°f|fahrenheit)?",
            "blood_pressure": r"bp\s*:?\s*(\d{2,3})/(\d{2,3})",
            "heart_rate": r"(?:hr|heart rate)\s*:?\s*(\d{2,3})",
            "respiratory_rate": r"(?:rr|respiratory rate)\s*:?\s*(\d{1,3})",
            "oxygen_saturation": r"(?:o2|spo2|oxygen)\s*:?\s*(\d{2,3})%?",
        }

    def extract(self, transcript: str) -> ExtractedFacts:
        """
        Extract structured facts from a clinical transcript.

        Args:
            transcript: Raw clinical encounter transcript

        Returns:
            ExtractedFacts object containing structured information
        """
        transcript_lower = transcript.lower()

        return ExtractedFacts(
            chief_complaint=self._extract_chief_complaint(transcript_lower),
            symptoms=self._extract_symptoms(transcript_lower),
            duration=self._extract_duration(transcript_lower),
            severity=self._extract_severity(transcript_lower),
            medications=self._extract_medications(transcript),
            allergies=self._extract_allergies(transcript),
            vital_signs=self._extract_vital_signs(transcript_lower),
            assessment=self._extract_assessment(transcript),
            plan=self._extract_plan(transcript),
            additional_info={},
        )

    def _extract_chief_complaint(self, transcript: str) -> Optional[str]:
        """Extract chief complaint from transcript."""
        # Look for common chief complaint patterns
        patterns = [
            r"chief complaint[:\s]+([^.?!\n]{10,100})",
            r"presenting (?:with|for)[:\s]+([^.?!\n]{10,100})",
            r"patient (?:complains of|reports)[:\s]+([^.?!\n]{10,100})",
        ]

        for pattern in patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None

    def _extract_symptoms(self, transcript: str) -> List[str]:
        """Extract symptoms mentioned in transcript."""
        symptoms = []

        for symptom in self.symptom_keywords:
            if symptom in transcript:
                symptoms.append(symptom)

        return list(set(symptoms))  # Remove duplicates

    def _extract_duration(self, transcript: str) -> Optional[str]:
        """Extract duration of symptoms."""
        for pattern in self.duration_patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                return match.group(0).strip()

        return None

    def _extract_severity(self, transcript: str) -> Optional[str]:
        """Extract severity assessment."""
        for severity, keywords in self.severity_keywords.items():
            for keyword in keywords:
                if keyword in transcript:
                    return severity

        return None

    def _extract_medications(self, transcript: str) -> List[str]:
        """Extract current medications."""
        medications = []

        # Look for medication section
        med_patterns = [
            r"(?:current medications|medications|meds)[:\s]+([^.?\n]{10,200})",
            r"taking[:\s]+([^.?\n]{10,100})",
        ]

        for pattern in med_patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                # Split by common separators
                med_text = match.group(1)
                meds = re.split(r"[,;]|\sand\s", med_text)
                medications.extend([m.strip() for m in meds if m.strip()])

        return medications

    def _extract_allergies(self, transcript: str) -> List[str]:
        """Extract known allergies."""
        allergies = []

        # Look for allergy mentions
        allergy_patterns = [
            r"allergies[:\s]+([^.?\n]{5,200})",
            r"allergic to[:\s]+([^.?\n]{5,100})",
        ]

        for pattern in allergy_patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                allergy_text = match.group(1).lower()

                # Check for "none" or similar
                if re.search(r"\b(none|nkda|no known)\b", allergy_text):
                    return ["NKDA"]

                # Split by separators
                allergs = re.split(r"[,;]|\sand\s", allergy_text)
                allergies.extend([a.strip() for a in allergs if a.strip()])

        return allergies if allergies else ["NKDA"]

    def _extract_vital_signs(self, transcript: str) -> Dict[str, str]:
        """Extract vital signs."""
        vital_signs = {}

        for vital_name, pattern in self.vital_signs_patterns.items():
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                if vital_name == "blood_pressure":
                    vital_signs[vital_name] = f"{match.group(1)}/{match.group(2)}"
                else:
                    vital_signs[vital_name] = match.group(1)

        return vital_signs

    def _extract_assessment(self, transcript: str) -> Optional[str]:
        """Extract clinical assessment."""
        # Look for assessment section
        patterns = [
            r"assessment[:\s]+([^.?\n]{10,300})",
            r"impression[:\s]+([^.?\n]{10,300})",
            r"diagnosis[:\s]+([^.?\n]{10,300})",
        ]

        for pattern in patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None

    def _extract_plan(self, transcript: str) -> List[str]:
        """Extract treatment plan items."""
        plan_items = []

        # Look for plan section
        pattern = r"plan[:\s]+([^?\n]{10,500})"
        match = re.search(pattern, transcript, re.IGNORECASE)

        if match:
            plan_text = match.group(1)
            # Split by numbered items or bullet points
            items = re.split(r"[\n;]|(?:\d+\.)", plan_text)
            plan_items = [item.strip() for item in items if item.strip()]

        return plan_items
