from statistics import mean
from vector_store import VectorStore
from evaluation_dataset import EVALUATION_DATASET


def evaluate_thresholds():

    store = VectorStore()

    thresholds = [
        None,
        0.3,
        0.4,
        0.5,
        0.55,
        0.6,
        0.65,
        0.7
    ]

    top_k_values = [1, 3, 5, 10]

    configurations = []

    for top_k in top_k_values:

        for threshold in thresholds:

            precision_scores = []
            recall_scores = []
            f1_scores = []
            chunk_counts = []

            for case in EVALUATION_DATASET:

                expected = set(case["relevant_chunks"])

                if not expected:
                    continue

                results = store.search(
                    case["question"],
                    top_k=top_k,
                    min_score=threshold
                )

                retrieved = {
                    result["chunk_id"]
                    for result in results
                }

                hits = len(retrieved & expected)

                precision = (
                    hits / len(retrieved)
                    if retrieved else 0
                )

                recall = hits / len(expected)

                f1 = (
                    2 * precision * recall /
                    (precision + recall)
                    if precision + recall else 0
                )

                precision_scores.append(precision)
                recall_scores.append(recall)
                f1_scores.append(f1)
                chunk_counts.append(len(retrieved))

            configurations.append({
                "top_k": top_k,
                "threshold": threshold,
                "precision": mean(precision_scores),
                "recall": mean(recall_scores),
                "f1": mean(f1_scores),
                "avg_chunks": mean(chunk_counts)
            })

    configurations.sort(
        key=lambda config: config["f1"],
        reverse=True
    )

    print("\n===== RETRIEVAL CONFIGURATIONS =====")

    for config in configurations:

        print(
            f"K={config['top_k']:2} | "
            f"Threshold={str(config['threshold']):5} | "
            f"Precision={config['precision']:.3f} | "
            f"Recall={config['recall']:.3f} | "
            f"F1={config['f1']:.3f} | "
            f"Avg chunks={config['avg_chunks']:.2f}"
        )


if __name__ == "__main__":
    evaluate_thresholds()