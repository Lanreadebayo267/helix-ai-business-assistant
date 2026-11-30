
from backend.llm.gemini_service import GeminiService
from backend.retrieval.rag_service import RAGService
from backend.retrieval.retriever import Retriever
from backend.vectorstore.chroma_store import ChromaVectorStore


def main():
    print("\nHELIX AI — END-TO-END RAG TEST")
    print("=" * 55)

    # Connect to the existing persistent knowledge base.
    vector_store = ChromaVectorStore()
    document_count = vector_store.count_documents()

    print(f"Knowledge-base chunks: {document_count}")

    if document_count == 0:
        print("ERROR: No documents found. Ingest the knowledge base first.")
        return

    # Initialize retrieval and Gemini.
    retriever = Retriever(vector_store=vector_store, top_k=3)
    gemini = GeminiService()
    rag = RAGService(
        retriever=retriever,
        gemini_service=gemini
    )

    # Questions that should be answerable from the documents.
    known_questions = [
        "How can I order a custom outfit?",
        "How does StyleJenich calculate custom outfit prices?",
        "What if I cannot provide my body measurements?",
    ]

    # Questions whose answers are not documented.
    unknown_questions = [
        "What percentage deposit must I pay?",
        "Which payment methods does StyleJenich accept?",
        "How many days does it take to complete a custom outfit?",
    ]

    print("\nPART A: QUESTIONS WITH DOCUMENTED ANSWERS")
    print("-" * 55)

    for question in known_questions:
        print(f"\nQuestion: {question}")

        try:
            result = rag.answer_question(question)

            print(f"Answer: {result['answer']}")
            print(f"Answerable: {result['answerable']}")
            print(f"Sources: {', '.join(result['sources']) or 'None'}")

            for evidence in result["evidence"]:
                print(
                    f"Evidence ({evidence['source']}): "
                    f"{evidence['quote']}"
                )

        except Exception as error:
            print(
                f"TEST ERROR: {type(error).__name__}: {error}"
            )

    print("\n\nPART B: QUESTIONS WITH UNDOCUMENTED ANSWERS")
    print("-" * 55)

    for question in unknown_questions:
        print(f"\nQuestion: {question}")

        try:
            result = rag.answer_question(question)

            print(f"Answer: {result['answer']}")
            print(f"Answerable: {result['answerable']}")
            print(f"Sources: {', '.join(result['sources']) or 'None'}")

            if result["answerable"]:
                print("WARNING: The system answered an undocumented question.")

        except Exception as error:
            print(
                f"TEST ERROR: {type(error).__name__}: {error}"
            )

    print("\n\nEND-TO-END TEST FINISHED")
    print("=" * 55)


if __name__ == "__main__":
    main()
