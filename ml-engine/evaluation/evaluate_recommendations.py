
import math
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output" / "evaluation"

K = 8

recommendations = pd.read_csv(
    OUTPUT_DIR / "all_recommendations.csv"
)

labels = pd.read_csv(
    OUTPUT_DIR / "relevance_labels.csv"
)

# Validate relevance scores

if labels["relevance"].isna().any():
    raise ValueError("Some relevance scores are missing.")

if not labels["relevance"].isin([0, 1, 2]).all():
    raise ValueError("Relevance scores must be 0, 1 or 2.")

if labels.duplicated(["userId", "productId"]).any():
    raise ValueError("Duplicate relevance labels found.")

# Combine recommendations with relevance scores

data = recommendations.merge(
    labels[["userId", "productId", "relevance"]],
    on=["userId", "productId"],
    how="left",
    validate="many_to_one"
)

if data["relevance"].isna().any():
    raise ValueError(
        "Some recommended products have no relevance label."
    )


def calculate_dcg(scores):

    return sum(
        (2 ** score - 1) / math.log2(rank + 2)
        for rank, score in enumerate(scores)
    )


results = []

print("===== RECOMMENDATION EVALUATION =====")


for (user_id, algorithm), group in data.groupby(
        ["userId", "algorithm"]
):

    group = group.sort_values("rank").head(K)

    if group["productId"].duplicated().any():
        raise ValueError("Duplicate recommended products.")

    scores = group["relevance"].tolist()

    # Relevance 1 or 2 is considered relevant

    relevant_returned = sum(
        score >= 1 for score in scores
    )

    highly_relevant = sum(
        score == 2 for score in scores
    )

    # All judged products for this customer

    customer_labels = labels[
        labels["userId"] == user_id
        ]

    total_relevant = (
            customer_labels["relevance"] >= 1
    ).sum()

    # Precision@8

    precision = relevant_returned / K

    # Pooled Recall@8

    recall = (
        relevant_returned / total_relevant
        if total_relevant > 0 else 0
    )

    # NDCG@8

    dcg = calculate_dcg(scores)

    ideal_scores = sorted(
        customer_labels["relevance"].tolist(),
        reverse=True
    )[:K]

    ideal_dcg = calculate_dcg(ideal_scores)

    ndcg = dcg / ideal_dcg if ideal_dcg > 0 else 0

    # Additional evaluation metrics

    high_relevance_rate = highly_relevant / K

    average_relevance = (
        float(np.mean(scores)) if scores else 0
    )

    results.append({
        "userId": user_id,
        "algorithm": algorithm,
        "productsReturned": len(scores),
        "relevantProducts": relevant_returned,
        "highlyRelevantProducts": highly_relevant,
        "precisionAt8": precision,
        "pooledRecallAt8": recall,
        "pooledNdcgAt8": ndcg,
        "highRelevanceRate": high_relevance_rate,
        "averageRelevance": average_relevance
    })


# Save detailed results

results_df = pd.DataFrame(results)

results_df.to_csv(
    OUTPUT_DIR / "recommendation_metrics.csv",
    index=False
)


# Calculate average metrics for each algorithm

summary = results_df.groupby(
    "algorithm",
    as_index=False
).mean(numeric_only=True)

summary = summary.drop(columns=["userId"])

summary.to_csv(
    OUTPUT_DIR / "recommendation_comparison.csv",
    index=False
)


print("\n===== FINAL RESEARCH COMPARISON =====")

print(
    summary.round(4).to_string(index=False)
)


# Generate comparison chart

metrics = [
    "precisionAt8",
    "pooledRecallAt8",
    "pooledNdcgAt8",
    "highRelevanceRate"
]

metric_names = [
    "Precision@8",
    "Pooled Recall@8",
    "Pooled NDCG@8",
    "Highly Relevant Rate"
]

x = np.arange(len(metrics))

width = 0.8 / len(summary)

plt.figure(figsize=(12, 6))

for i, (_, row) in enumerate(summary.iterrows()):

    offset = (
                     i - (len(summary) - 1) / 2
             ) * width

    values = [
        row[metric] for metric in metrics
    ]

    bars = plt.bar(
        x + offset,
        values,
        width,
        label=row["algorithm"]
    )

    plt.bar_label(
        bars,
        fmt="%.2f",
        fontsize=9,
        padding=3
    )

plt.xticks(x, metric_names)
plt.ylabel("Evaluation Score")
plt.ylim(0, 1.15)

plt.title(
    "ShopSphere Recommendation Algorithm Comparison"
)

plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "recommendation_comparison.png",
    dpi=200
)

plt.close()


print("\n===== EVALUATION COMPLETED =====")
print("Results saved to:", OUTPUT_DIR)

print(
    "\nNote: Results are based on a simulated "
    "customer case study with synthetic relevance labels."
)
