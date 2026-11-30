
import json
import re

from backend.llm.gemini_service import GeminiService
from backend.retrieval.retriever import Retriever


class RAGResponseError(Exception):
    """Raised when Gemini returns an invalid RAG response."""


class RAGService:
    """Combines knowledge retrieval with evidence-grounded Gemini responses."""

    FALLBACK_MESSAGE = (
        "I couldn't find enough confirmed information in "
        "StyleJenich Fashion's knowledge base to answer that "
        "question accurately. Please contact StyleJenich through "
        "Instagram @StyleJenich1 or Facebook StyleJenich Fashion "
        "for clarification."
    )

    SYSTEM_INSTRUCTION = """
You are HELIX, the AI business assistant for StyleJenich Fashion.

Answer customer questions using ONLY the supplied knowledge-base evidence.

STRICT RULES:

1. Never invent prices, payment methods, policies, timelines,
   product availability, measurements, contact details, or services.

2. Retrieved knowledge-base passages are the only source of
   factual business information.

3. Conversation history helps interpret follow-up questions.
   It is NOT evidence of business facts.

4. If the evidence does not directly support the answer,
   mark the question as unanswerable.

5. If the evidence supports only part of the answer,
   do not invent missing details.

6. Never reveal or guess the business's physical address.

7. Every factual answer must include at least one exact,
   verbatim quotation from a retrieved knowledge-base passage.

8. Each quotation must be paired with its original filename.

9. Never invent or modify quotations.

10. Return valid JSON only. Do not use Markdown fences.

Required JSON structure when answerable:

{
    "answerable": true,
    "answer": "Your evidence-based answer.",
    "evidence": [
        {
            "source": "custom_orders.txt",
            "quote": "An exact quotation from the supplied evidence."
        }
    ]
}

When evidence is insufficient:

{
    "answerable": false,
    "answer": "",
    "evidence": []
}

Only cite source filenames supplied in the retrieved evidence.
"""

    def __init__(
        self,
        retriever: Retriever,
        gemini_service: GeminiService,
    ):
        self.retriever = retriever
        self.gemini_service = gemini_service

    def answer_question(
        self,
        question: str,
        conversation_history: list[dict] | None = None,
    ) -> dict:
        """Retrieve evidence and generate a grounded answer."""

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        question = question.strip()

        # Step 1: Retrieve relevant knowledge-base passages.
        matches = self.retriever.retrieve(question)

        if not matches:
            return self._fallback_response()

        # Step 2: Prepare evidence and track retrieved passages.
        evidence = []
        source_passages = {}

        for match in matches:
            metadata = match.get("metadata") or {}
            source = (
                metadata.get("source")
                or metadata.get("filename")
            )
            text = match.get("text")

            if not isinstance(source, str) or not source.strip():
                continue

            if not isinstance(text, str) or not text.strip():
                continue

            evidence.append({
                "source": source,
                "text": text,
            })

            source_passages.setdefault(source, []).append(text)

        if not evidence:
            return self._fallback_response()

        # Step 3: Prepare recent conversation history.
        history = self._prepare_history(conversation_history)

        # Step 4: Construct the grounded prompt.
        prompt = f"""
CUSTOMER QUESTION:
{question}

RECENT CONVERSATION HISTORY:
{history}

KNOWLEDGE-BASE EVIDENCE:
{json.dumps(evidence, ensure_ascii=False, indent=2)}

AVAILABLE SOURCE FILENAMES:
{json.dumps(sorted(source_passages))}

Answer the customer's question using the evidence above.

Every factual answer must include exact supporting quotations.
If the evidence is insufficient, mark the question unanswerable.

Return the required JSON structure.
"""

        # Step 5: Generate an evidence-grounded answer.
        raw_response = self.gemini_service.generate_response(
            prompt=prompt,
            system_instruction=self.SYSTEM_INSTRUCTION,
            temperature=0.1,
            max_output_tokens=800,
        )

        # Step 6: Validate Gemini's JSON response.
        try:
            result = json.loads(raw_response)
        except (json.JSONDecodeError, TypeError) as exc:
            raise RAGResponseError(
                "Gemini returned an invalid structured response."
            ) from exc

        if not isinstance(result, dict):
            raise RAGResponseError(
                "Gemini returned an unexpected response structure."
            )

        answerable = result.get("answerable")

        if not isinstance(answerable, bool):
            raise RAGResponseError(
                "Gemini did not provide a valid answerability decision."
            )

        if not answerable:
            return self._fallback_response()

        answer = result.get("answer")
        claimed_evidence = result.get("evidence")

        if not isinstance(answer, str) or not answer.strip():
            return self._fallback_response()

        if not isinstance(claimed_evidence, list) or not claimed_evidence:
            return self._fallback_response()

        # Step 7: Verify every quotation against its retrieved passage.
        verified_evidence = []

        for item in claimed_evidence:
            if not isinstance(item, dict):
                return self._fallback_response()

            source = item.get("source")
            quote = item.get("quote")

            if not isinstance(source, str):
                return self._fallback_response()

            if not isinstance(quote, str) or not quote.strip():
                return self._fallback_response()

            if source not in source_passages:
                return self._fallback_response()

            if not self._quote_exists(
                quote,
                source_passages[source],
            ):
                return self._fallback_response()

            verified_evidence.append({
                "source": source,
                "quote": quote.strip(),
            })

        # Step 8: Return only verified source references.
        verified_sources = sorted({
            item["source"] for item in verified_evidence
        })

        return {
            "answer": answer.strip(),
            "answerable": True,
            "sources": verified_sources,
            "evidence": verified_evidence,
        }

    @staticmethod
    def _quote_exists(quote: str, passages: list[str]) -> bool:
        """Check whether a quotation exists in a retrieved passage."""

        def normalize(text: str) -> str:
            return re.sub(r"\s+", " ", text).strip()

        normalized_quote = normalize(quote)

        if not normalized_quote:
            return False

        return any(
            normalized_quote in normalize(passage)
            for passage in passages
        )

    @staticmethod
    def _prepare_history(
        conversation_history: list[dict] | None,
    ) -> str:
        """Format recent conversation turns."""

        if not conversation_history:
            return "No previous conversation."

        recent_messages = conversation_history[-6:]
        formatted_messages = []

        for message in recent_messages:
            if not isinstance(message, dict):
                continue

            role = message.get("role")
            content = message.get("content")

            if role not in {"user", "assistant"}:
                continue

            if not isinstance(content, str) or not content.strip():
                continue

            formatted_messages.append(
                f"{role.upper()}: {content.strip()}"
            )

        return (
            "\n".join(formatted_messages)
            if formatted_messages
            else "No previous conversation."
        )

    def _fallback_response(self) -> dict:
        """Return a safe response when evidence is insufficient."""

        return {
            "answer": self.FALLBACK_MESSAGE,
            "answerable": False,
            "sources": [],
            "evidence": [],
        }
