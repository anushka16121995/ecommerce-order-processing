
import math
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output" / "evaluation"

recommendations = pd.read_csv(
    OUTPUT_DIR / "all_recommendations.csv"
)

clusters = pd.read_csv(
    BASE_DIR / "output" / "product_clusters.csv"
)

data = recommendations.merge(
    clusters[["productId", "cluster"]],
    on="productId",
    how="left",
    validate="many_to_one"
)

total_clusters = clusters["cluster"].nunique()

results = []

print("===== RECOMMENDATION DIVERSITY =====")

for (user_id, algorithm), group in data.groupby(
        ["userId", "algorithm"]
):

    group = group.sort_values("rank").head(8)

    known = group.dropna(subset=["cluster"])

    counts = known["cluster"].value_counts()

    unique_clusters = len(counts)

    cluster_coverage = (
        unique_clusters / total_clusters
        if total_clusters else 0
    )

    probabilities = counts / counts.sum()

    entropy = -sum(
        p * math.log2(p)
        for p in probabilities
        if p > 0
    )

    dominant_cluster_share = (
        float(probabilities.max())
        if not probabilities.empty else 0
    )

    results.append({
        "userId": user_id,
        "algorithm": algorithm,
        "productsReturned": len(group),
        "productsWithClusters": len(known),
        "missingClusterAssignments":
            len(group) - len(known),
        "uniqueClusters": unique_clusters,
        "clusterCoverage": cluster_coverage,
        "clusterEntropy": entropy,
        "dominantClusterShare":
            dominant_cluster_share
    })

    print("\nAlgorithm:", algorithm)
    print("Unique clusters:", unique_clusters)
    print("Cluster coverage:", round(cluster_coverage, 4))
    print("Cluster entropy:", round(entropy, 4))
    print("Dominant cluster share:",
          round(dominant_cluster_share, 4))
    print("Missing cluster assignments:",
          len(group) - len(known))


df = pd.DataFrame(results)

df.to_csv(
    OUTPUT_DIR / "recommendation_diversity.csv",
    index=False
)

summary = df.groupby(
    "algorithm",
    as_index=False
)["uniqueClusters"].mean()

plt.figure(figsize=(9, 5))

bars = plt.bar(
    summary["algorithm"],
    summary["uniqueClusters"]
)

plt.bar_label(bars, fmt="%.1f", padding=3)

plt.ylabel("Number of distinct product clusters")
plt.title("Recommendation Diversity Comparison")
plt.ylim(0, max(1, total_clusters) + 1)
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "recommendation_diversity.png",
    dpi=200
)

plt.close()

print("\n===== FINAL DIVERSITY RESULTS =====")
print(df.round(4).to_string(index=False))

print("\nResults saved to:", OUTPUT_DIR)
