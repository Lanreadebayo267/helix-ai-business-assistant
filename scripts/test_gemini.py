
from backend.llm.gemini_service import (
    GeminiService,
    LLMConfigurationError,
    LLMGenerationError,
)


def main():
    try:
        gemini = GeminiService()

        response = gemini.generate_response(
            prompt="Reply with exactly this sentence: HELIX is connected to Gemini.",
            system_instruction=(
                "You are HELIX, an AI business assistant. "
                "Follow the user's instructions precisely."
            ),
            temperature=0.2,
            max_output_tokens=100,
        )

        print("\nGemini API connection successful!")
        print("Model:", gemini.model_name)
        print("Response:", response)

    except LLMConfigurationError as error:
        print("Configuration error:", error)

    except LLMGenerationError as error:
        print("Gemini API request failed:", error)
        if error.__cause__:
            print("Underlying error type:", type(error.__cause__).__name__)


if __name__ == "__main__":
    main()

from backend.llm.gemini_service import (
    GeminiService,
    LLMConfigurationError,
    LLMGenerationError,
)


def main():
    try:
        gemini = GeminiService()

        response = gemini.generate_response(
            prompt="Reply with exactly this sentence: HELIX is connected to Gemini.",
            system_instruction=(
                "You are HELIX, an AI business assistant. "
                "Follow the user's instructions precisely."
            ),
            temperature=0.2,
            max_output_tokens=100,
        )

        print("\nGemini API connection successful!")
        print("Model:", gemini.model_name)
        print("Response:", response)

    except LLMConfigurationError as error:
        print("Configuration error:", error)

    except LLMGenerationError as error:
        cause = error.__cause__

        print("\nGemini API request failed.")
        print("Error type:", type(cause).__name__ if cause else "Unknown")

        if cause:
            print("HTTP status code:", getattr(cause, "code", "Not available"))
            print("Error message:", getattr(cause, "message", str(cause)))


if __name__ == "__main__":
    main()
