
import json

import pytest

from backend.retrieval.rag_service import (
    RAGResponseError,
    RAGService,
)


class FakeRetriever:
    def __init__(self, matches=None):
        self.matches = matches or []
        self.last_query = None

    def retrieve(self, query):
        self.last_query = query
        return self.matches


class FakeGeminiService:
    def __init__(self, response):
        self.response = response
        self.last_prompt = None

    def generate_response(
        self,
        prompt,
        system_instruction=None,
        temperature=0.2,
        max_output_tokens=1024,
    ):
        self.last_prompt = prompt
        return self.response


@pytest.fixture
def sample_matches():
    return [
        {
            "chunk_id": "custom_orders_0",
            "text": (
                "Customers can select an outfit sample from "
                "StyleJenich's website or social media."
            ),
            "metadata": {
                "source": "custom_orders.txt",
                "file_type": "txt",
            },
            "distance": 0.15,
        },
        {
            "chunk_id": "custom_orders_1",
            "text": (
                "Customers can provide their own measurements "
                "or visit physically for measurement assistance."
            ),
            "metadata": {
                "source": "custom_orders.txt",
                "file_type": "txt",
            },
            "distance": 0.20,
        },
    ]


def create_service(matches, response):
    retriever = FakeRetriever(matches)
    gemini = FakeGeminiService(response)

    service = RAGService(
        retriever=retriever,
        gemini_service=gemini,
    )

    return service, retriever, gemini


def valid_response():
    return json.dumps({
        "answerable": True,
        "answer": (
            "Customers can select an outfit sample from "
            "StyleJenich's website or social media."
        ),
        "evidence": [
            {
                "source": "custom_orders.txt",
                "quote": (
                    "Customers can select an outfit sample from "
                    "StyleJenich's website or social media."
                ),
            }
        ],
    })


def test_generates_answer_with_verified_evidence(sample_matches):
    service, retriever, gemini = create_service(
        sample_matches,
        valid_response(),
    )

    result = service.answer_question(
        "How can I select an outfit?"
    )

    assert result["answerable"] is True
    assert "select an outfit sample" in result["answer"]
    assert result["sources"] == ["custom_orders.txt"]
    assert result["evidence"][0]["source"] == "custom_orders.txt"
    assert retriever.last_query == "How can I select an outfit?"
    assert "KNOWLEDGE-BASE EVIDENCE" in gemini.last_prompt


def test_returns_fallback_when_no_documents_are_found():
    service, _, gemini = create_service([], "{}")

    result = service.answer_question(
        "What is the deposit percentage?"
    )

    assert result["answerable"] is False
    assert result["sources"] == []
    assert result["evidence"] == []
    assert "couldn't find enough confirmed information" in (
        result["answer"]
    )
    assert gemini.last_prompt is None


def test_rejects_empty_question(sample_matches):
    service, _, _ = create_service(
        sample_matches,
        "{}",
    )

    with pytest.raises(ValueError):
        service.answer_question("   ")


def test_returns_fallback_when_gemini_cannot_answer(
    sample_matches,
):
    response = json.dumps({
        "answerable": False,
        "answer": "",
        "evidence": [],
    })

    service, _, _ = create_service(
        sample_matches,
        response,
    )

    result = service.answer_question(
        "What percentage deposit is required?"
    )

    assert result["answerable"] is False
    assert result["sources"] == []
    assert result["evidence"] == []


def test_rejects_unretrieved_source(sample_matches):
    response = json.dumps({
        "answerable": True,
        "answer": "The deposit is 50%.",
        "evidence": [
            {
                "source": "invented_document.txt",
                "quote": "The deposit is 50%.",
            }
        ],
    })

    service, _, _ = create_service(
        sample_matches,
        response,
    )

    result = service.answer_question(
        "What is the deposit percentage?"
    )

    assert result["answerable"] is False
    assert result["sources"] == []


def test_rejects_fabricated_quote(sample_matches):
    response = json.dumps({
        "answerable": True,
        "answer": "The deposit is 50%.",
        "evidence": [
            {
                "source": "custom_orders.txt",
                "quote": "Customers must pay a 50% deposit.",
            }
        ],
    })

    service, _, _ = create_service(
        sample_matches,
        response,
    )

    result = service.answer_question(
        "What is the deposit percentage?"
    )

    assert result["answerable"] is False
    assert result["sources"] == []


def test_rejects_invalid_json_response(sample_matches):
    service, _, _ = create_service(
        sample_matches,
        "This is not valid JSON.",
    )

    with pytest.raises(RAGResponseError):
        service.answer_question(
            "How can I order a custom outfit?"
        )


def test_includes_conversation_history(sample_matches):
    service, _, gemini = create_service(
        sample_matches,
        valid_response(),
    )

    history = [
        {
            "role": "user",
            "content": "I want to order a custom dress.",
        },
        {
            "role": "assistant",
            "content": "You can select a sample design.",
        },
    ]

    service.answer_question(
        "Can I provide my measurements?",
        conversation_history=history,
    )

    assert "I want to order a custom dress." in (
        gemini.last_prompt
    )
    assert "You can select a sample design." in (
        gemini.last_prompt
    )


def test_rejects_empty_answer(sample_matches):
    response = json.dumps({
        "answerable": True,
        "answer": "   ",
        "evidence": [
            {
                "source": "custom_orders.txt",
                "quote": (
                    "Customers can select an outfit sample from "
                    "StyleJenich's website or social media."
                ),
            }
        ],
    })

    service, _, _ = create_service(
        sample_matches,
        response,
    )

    result = service.answer_question(
        "How can I order a custom outfit?"
    )

    assert result["answerable"] is False
    assert result["sources"] == []


def test_accepts_quote_with_different_whitespace(sample_matches):
    response = json.dumps({
        "answerable": True,
        "answer": "Customers can select a sample outfit.",
        "evidence": [
            {
                "source": "custom_orders.txt",
                "quote": (
                    "Customers can select an outfit sample from "
                    "StyleJenich's website or social media."
                ),
            }
        ],
    })

    service, _, _ = create_service(
        sample_matches,
        response,
    )

    result = service.answer_question(
        "How can I select an outfit?"
    )

    assert result["answerable"] is True


def test_rejects_answer_without_evidence(sample_matches):
    response = json.dumps({
        "answerable": True,
        "answer": "Customers can select a sample outfit.",
        "evidence": [],
    })

    service, _, _ = create_service(
        sample_matches,
        response,
    )

    result = service.answer_question(
        "How can I select an outfit?"
    )

    assert result["answerable"] is False
    assert result["sources"] == []
