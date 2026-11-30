
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


class LLMConfigurationError(Exception):
    """Raised when the Gemini configuration is missing or invalid."""


class LLMGenerationError(Exception):
    """Raised when Gemini fails to generate a response."""


class GeminiService:
    """Handles communication between HELIX and Google's Gemini API."""

    def __init__(self, client=None):
        load_dotenv()

        self.api_key = os.getenv("HELIX_AI_KEY")
        self.model_name = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.1-flash-lite"
        )

        if not self.api_key and client is None:
            raise LLMConfigurationError(
                "HELIX_AI_KEY is missing from the environment."
            )

        # Allow a fake client to be injected during unit tests.
        self.client = client or genai.Client(api_key=self.api_key)

    def generate_response(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.2,
        max_output_tokens: int = 1024,
    ) -> str:
        """Generate a response using Gemini."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config,
            )

            answer = response.text

            if not answer or not answer.strip():
                raise LLMGenerationError(
                    "Gemini returned an empty response."
                )

            return answer.strip()

        except LLMGenerationError:
            raise

        except Exception as exc:
            raise LLMGenerationError(
                "Gemini could not generate a response. "
                "Check the API configuration and try again."
            ) from exc
