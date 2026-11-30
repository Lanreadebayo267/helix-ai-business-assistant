
from backend.retrieval.retriever import Retriever
from backend.vectorstore.chroma_store import ChromaVectorStore


TEST_CASES = [
    {
        "question": "How can I order a custom outfit?",
        "expected_source": "custom_orders.txt",
    },
    {
        "question": "How does StyleJenich calculate custom outfit prices?",
        "expected_source": "frequently_asked_questions.txt",
    },
    {
        "question": "What if I cannot provide my body measurements?",
        "expected_source": "custom_orders.txt",
    },
    {
        "question": "Does StyleJenich offer ready-made clothing?",
        "expected_source": "streetwear.txt",
    },
    {
        "question": "Where can customers contact StyleJenich?",
        "expected_source": "contact_information.txt",
    },
    {
        "question": "Can I request an outfit using a picture from Instagram?",
        "expected_source": "custom_orders.txt",
    },
    {
        "question": "Is a deposit required for custom clothing?",
        "expected_source": "custom_orders.txt",
    },
    {
        "question": "What factors determine the cost of making an outfit?",
        "expected_source": "frequently_asked_questions.txt",
    },
    {
        "question": "Where can I find StyleJenich designs online?",
        "expected_source": "frequently_asked_questions.txt",
    },
    {
        "question": "Are streetwear products made to order?",
        "expected_source": "streetwear.txt",
    },
]


def main():
    vector_store = ChromaVectorStore()
    retriever = Retriever(vector_store, top_k=3)

    if vector_store.count_documents() == 0:
        raise RuntimeError("The knowledge base is empty.")

    top_1_correct = 0
    hit_at_3 = 0
    successful_ranks = []

    print("STYLEJENICH RETRIEVAL EVALUATION")
    print("=" * 60)

    for index, test_case in enumerate(TEST_CASES, start=1):
        question = test_case["question"]
        expected = test_case["expected_source"]

        results = retriever.retrieve(question)

        sources = [
            result["metadata"]["source"]
            for result in results
        ]

        correct_rank = next(
            (
                rank
                for rank, source in enumerate(sources, start=1)
                if source == expected
            ),
            None,
        )

        if correct_rank == 1:
            top_1_correct += 1

        if correct_rank is not None:
            hit_at_3 += 1
            successful_ranks.append(correct_rank)

        status = "PASS" if correct_rank is not None else "FAIL"

        print(f"\nTest {index}: {status}")
        print(f"Question: {question}")
        print(f"Expected: {expected}")
        print(f"Retrieved: {sources}")
        print(f"Expected document rank: {correct_rank}")

    total = len(TEST_CASES)

    top_1_accuracy = top_1_correct / total * 100
    hit_at_3_score = hit_at_3 / total * 100

    average_rank = (
        sum(successful_ranks) / len(successful_ranks)
        if successful_ranks
        else None
    )

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)
    print(f"Total questions: {total}")
    print(f"Top-1 accuracy: {top_1_accuracy:.2f}%")
    print(f"Hit@3: {hit_at_3_score:.2f}%")
    print(f"Average successful rank: {average_rank}")
    print(f"Correct documents retrieved: {hit_at_3}/{total}")


if __name__ == "__main__":
    main()
