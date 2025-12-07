"""
Example test script for Clinical Note Generator.
This demonstrates how to use the API and can verify the setup works.

IMPORTANT: All examples use synthetic data with NO PHI.
"""

import requests
import json
from typing import Dict, Any


def test_note_generation(base_url: str = "http://localhost:8000"):
    """Test the note generation endpoint with example data."""

    # Example 1: H&P Note
    print("=" * 60)
    print("Example 1: History & Physical Note")
    print("=" * 60)

    hp_request = {
        "transcript": (
            "Patient presents with persistent cough for 3 weeks. "
            "Reports mild fever and fatigue. No shortness of breath. "
            "Current medications: lisinopril 10mg daily. "
            "Allergies: penicillin. "
            "Vitals: temp 99.5F, BP 128/82, HR 76, RR 16, O2 98%. "
            "Assessment: likely upper respiratory infection. "
            "Plan: prescribe azithromycin, rest, fluids, follow up in 1 week if symptoms persist."
        ),
        "template_type": "hp",
    }

    response = requests.post(f"{base_url}/generate_note", json=hp_request)

    if response.status_code == 200:
        result = response.json()
        print("\n✓ SUCCESS\n")
        print("Generated Note:")
        print("-" * 60)
        print(result["note_text"])
        print("-" * 60)
        print(f"\nProcessing time: {result['metadata']['processing_time_ms']:.2f}ms")
        print(f"LLM clarity used: {result['metadata']['llm_clarity_used']}")
        print(f"Session ID: {result['metadata']['session_id']}")
    else:
        print(f"\n✗ FAILED: {response.status_code}")
        print(response.text)

    # Example 2: Progress Note
    print("\n" + "=" * 60)
    print("Example 2: Progress Note")
    print("=" * 60)

    progress_request = {
        "transcript": (
            "Patient reports improvement in abdominal pain since last visit. "
            "Pain now mild, occurring only after meals. "
            "No nausea or vomiting. Appetite improved. "
            "Current medications: omeprazole 20mg daily, ongoing. "
            "Vitals: BP 118/76, HR 68, temp 98.2F. "
            "Assessment: gastritis, improving with treatment. "
            "Plan: continue omeprazole for 2 more weeks, dietary modifications, follow-up in 1 month."
        ),
        "template_type": "progress",
    }

    response = requests.post(f"{base_url}/generate_note", json=progress_request)

    if response.status_code == 200:
        result = response.json()
        print("\n✓ SUCCESS\n")
        print("Generated Note:")
        print("-" * 60)
        print(result["note_text"])
        print("-" * 60)
        print(f"\nProcessing time: {result['metadata']['processing_time_ms']:.2f}ms")

        print("\nExtracted Facts:")
        print(json.dumps(result["extracted_facts"], indent=2))
    else:
        print(f"\n✗ FAILED: {response.status_code}")
        print(response.text)


def test_health_check(base_url: str = "http://localhost:8000"):
    """Test the health check endpoint."""
    print("\n" + "=" * 60)
    print("Health Check")
    print("=" * 60)

    response = requests.get(f"{base_url}/health")

    if response.status_code == 200:
        health = response.json()
        print("\n✓ Service is healthy\n")
        print(json.dumps(health, indent=2))
    else:
        print(f"\n✗ Health check failed: {response.status_code}")
        print(response.text)


def test_invalid_input(base_url: str = "http://localhost:8000"):
    """Test validation with invalid input."""
    print("\n" + "=" * 60)
    print("Testing Input Validation")
    print("=" * 60)

    # Test 1: Empty transcript
    invalid_request = {"transcript": "", "template_type": "hp"}

    response = requests.post(f"{base_url}/generate_note", json=invalid_request)

    if response.status_code == 422:
        print("\n✓ Validation correctly rejected empty transcript")
    else:
        print(f"\n✗ Expected validation error, got: {response.status_code}")

    # Test 2: Invalid template type
    invalid_request = {
        "transcript": "Some valid transcript text here",
        "template_type": "invalid_type",
    }

    response = requests.post(f"{base_url}/generate_note", json=invalid_request)

    if response.status_code == 422:
        print("✓ Validation correctly rejected invalid template type")
    else:
        print(f"\n✗ Expected validation error, got: {response.status_code}")


if __name__ == "__main__":
    BASE_URL = "http://localhost:8000"

    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║  Clinical Note Generator - Test Suite                   ║")
    print("║  Testing API with synthetic data (NO PHI)               ║")
    print("╚" + "=" * 58 + "╝")
    print()

    try:
        # Test health check
        test_health_check(BASE_URL)

        # Test note generation
        test_note_generation(BASE_URL)

        # Test input validation
        test_invalid_input(BASE_URL)

        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: Cannot connect to the API")
        print(f"  Make sure the server is running at {BASE_URL}")
        print("  Start it with: python app/main.py")
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
