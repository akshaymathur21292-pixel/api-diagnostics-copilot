from statistics import mean
from vector_store import VectorStore
from evaluation_dataset import EVALUATION_DATASET


def evaluate_retrieval(top_k=3):

    store = VectorStore()

    precision_scores = []
    recall_scores = []

    for case in EVALUATION_DATASET:

        expected = set(case["relevant_chunks"])

        if not expected:
            continue

        results = store.search(
            case["question"],
            top_k=top_k
        )



        print(f"\nQuestion: {case['question']}")
        print("Ranked retrieval results:")

        for rank, result in enumerate(results, start=1):

            is_relevant = (
                result["chunk_id"] in expected
            )

            print(
                f"Rank: {rank} | "
                f"Chunk: {result['chunk_id']} | "
                f"Score: {result['score']:.4f} | "
                f"Relevant: {is_relevant}"
            )



        retrieved = {
            result["chunk_id"]
            for result in results
        }

        relevant_retrieved = retrieved & expected

        precision = (
            len(relevant_retrieved) / len(retrieved)
            if retrieved else 0
        )

        recall = len(relevant_retrieved) / len(expected)

        precision_scores.append(precision)
        recall_scores.append(recall)

        print("\n--------------------")
        print("Test:", case["id"])
        print("Question:", case["question"])
        print("Expected:", expected)
        print("Retrieved:", retrieved)
        print("Precision:", round(precision, 3))
        print("Recall:", round(recall, 3))

    print("\n===== FINAL RESULTS =====")
    print("Top K:", top_k)
    print("Average precision:", round(mean(precision_scores), 3))
    print("Average recall:", round(mean(recall_scores), 3))


if __name__ == "__main__":
    evaluate_retrieval(top_k=10)