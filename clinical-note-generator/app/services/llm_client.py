"""LLM client for Claude via AWS Bedrock."""

import json
import boto3
from typing import Optional, Dict, Any
from botocore.exceptions import ClientError
from app.config import settings


class ClaudeLLMClient:
    """Client for interacting with Claude via AWS Bedrock."""

    def __init__(self):
        """Initialize the Bedrock client."""
        # Initialize boto3 client for Bedrock
        session_kwargs = {"region_name": settings.aws_region}

        if settings.aws_access_key_id and settings.aws_secret_access_key:
            session_kwargs["aws_access_key_id"] = settings.aws_access_key_id
            session_kwargs["aws_secret_access_key"] = settings.aws_secret_access_key

        self.bedrock_runtime = boto3.client("bedrock-runtime", **session_kwargs)
        self.model_id = settings.bedrock_model_id

    def improve_clarity(self, note_text: str) -> str:
        """
        Use LLM to improve clarity and readability of a clinical note.

        IMPORTANT: This method only improves clarity and grammar.
        It does NOT add new medical information or change clinical content.

        Args:
            note_text: The raw clinical note generated from templates

        Returns:
            Improved version of the note with better clarity
        """
        prompt = self._build_clarity_prompt(note_text)

        try:
            response = self._invoke_model(prompt)
            return response.strip()
        except Exception as e:
            # If LLM fails, return original note
            print(f"LLM clarity improvement failed: {e}")
            return note_text

    def _build_clarity_prompt(self, note_text: str) -> str:
        """Build a prompt for clarity improvement."""
        return f"""You are a clinical documentation assistant. Your ONLY job is to improve the clarity, grammar, and readability of the following clinical note.

CRITICAL RULES:
1. DO NOT add any new medical information
2. DO NOT change any clinical facts, diagnoses, or plans
3. DO NOT infer or add details not present in the original
4. ONLY improve grammar, sentence structure, and clarity
5. Keep all section headers exactly as they are
6. Maintain professional medical documentation style

Original Note:
{note_text}

Provide the improved version with better clarity and readability, but NO new medical content:"""

    def _invoke_model(self, prompt: str) -> str:
        """
        Invoke the Bedrock model with a prompt.

        Args:
            prompt: The prompt to send to Claude

        Returns:
            The model's response text
        """
        # Prepare the request body for Claude 3
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": settings.llm_max_tokens,
            "temperature": settings.llm_temperature,
            "messages": [{"role": "user", "content": prompt}],
        }

        try:
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body),
                contentType="application/json",
                accept="application/json",
            )

            # Parse response
            response_body = json.loads(response["body"].read())

            # Extract text from Claude 3 response format
            if "content" in response_body and len(response_body["content"]) > 0:
                return response_body["content"][0]["text"]
            else:
                raise ValueError("Unexpected response format from Bedrock")

        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            error_message = e.response["Error"]["Message"]
            raise Exception(f"Bedrock API error ({error_code}): {error_message}")

    def health_check(self) -> Dict[str, Any]:
        """
        Check if the Bedrock client is properly configured.

        Returns:
            Dictionary with health status
        """
        try:
            # Try a minimal invocation to test connectivity
            test_prompt = "Respond with OK if you receive this."
            response = self._invoke_model(test_prompt)
            return {
                "status": "healthy",
                "model_id": self.model_id,
                "region": settings.aws_region,
                "test_response": response[:50],
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "model_id": self.model_id,
                "region": settings.aws_region,
                "error": str(e),
            }
