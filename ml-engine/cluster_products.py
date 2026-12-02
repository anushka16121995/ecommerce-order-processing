
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA
from sklearn.preprocessing import normalize


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

# Load existing product embeddings
with open(
        DATA_DIR / "product_embeddings.json",
        "r",
        encoding="utf-8"
) as file:
    records = json.load(file)

products = []
embeddings = []
seen_ids = set()

# Extract product information and vectors
for record in records:

    product_id = record.get("productId")
    product_name = record.get("productName")
    embedding = record.get("embedding")

    if product_id is None or embedding is None:
        continue

    if product_id in seen_ids:
        continue

    try:
        if isinstance(embedding, str):
            embedding = json.loads(embedding)

        vector = np.asarray(embedding, dtype=float)

        if vector.ndim != 1 or vector.size == 0:
            continue

        if not np.all(np.isfinite(vector)):
            continue

        if np.linalg.norm(vector) == 0:
            continue

        if embeddings and len(vector) != len(embeddings[0]):
            continue

    except (ValueError, TypeError):
        continue

    products.append({
        "productId": product_id,
        "productName": product_name or f"Product {product_id}"
    })

    embeddings.append(vector)
    seen_ids.add(product_id)


if len(embeddings) < 3:
    raise ValueError("Not enough valid embeddings for clustering.")

X = np.asarray(embeddings, dtype=float)

# Normalize embeddings before clustering
X = normalize(X)

print("===== PRODUCT CLUSTERING =====")
print("Total API records:", len(records))
print("Valid unique products:", len(products))
print("Embedding dimensions:", X.shape[1])

# Evaluate different cluster counts
scores = []
best_score = -float("inf")
best_k = None
best_labels = None

max_k = min(12, len(X) - 1)

print("\n===== EVALUATING CLUSTERS =====")

for k in range(2, max_k + 1):

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=20
    )

    labels = model.fit_predict(X)

    unique_labels = len(np.unique(labels))

    if unique_labels < 2 or unique_labels >= len(X):
        continue

    score = silhouette_score(
        X,
        labels,
        metric="euclidean"
    )

    scores.append({
        "clusters": k,
        "silhouetteScore": float(score)
    })

    print(f"Clusters: {k}, Score: {score:.4f}")

    if score > best_score:
        best_score = score
        best_k = k
        best_labels = labels


if best_labels is None:
    raise ValueError("Unable to identify valid clusters.")

print("\n===== BEST RESULT =====")
print("Selected number of clusters:", best_k)
print("Silhouette score:", round(best_score, 4))

# Attach cluster assignments to products
df = pd.DataFrame(products)

df["cluster"] = best_labels

print("\n===== CLUSTER SIZES =====")
print(df["cluster"].value_counts().sort_index())

# Display example products from each cluster
for cluster_id in sorted(df["cluster"].unique()):

    group = df[df["cluster"] == cluster_id]

    print(f"\nCluster {cluster_id}: {len(group)} products")

    for name in group["productName"].head(8):
        print(" -", name)

# Save cluster assignments
df.to_csv(
    OUTPUT_DIR / "product_clusters.csv",
    index=False
)

df.to_json(
    OUTPUT_DIR / "product_clusters.json",
    orient="records",
    indent=2
)

# Save evaluation scores
scores_df = pd.DataFrame(scores)

scores_df.to_csv(
    OUTPUT_DIR / "clustering_evaluation.csv",
    index=False
)

# Generate silhouette score chart
plt.figure(figsize=(10, 5))

plt.plot(
    scores_df["clusters"],
    scores_df["silhouetteScore"],
    marker="o"
)

plt.axvline(
    best_k,
    linestyle="--",
    label=f"Selected K = {best_k}"
)

plt.title("Product Clustering Evaluation")
plt.xlabel("Number of Clusters")
plt.ylabel("Silhouette Score")
plt.xticks(scores_df["clusters"])
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "silhouette_scores.png",
    dpi=200
)

plt.close()

# Reduce embeddings to two dimensions for visualization
pca = PCA(n_components=2)

coordinates = pca.fit_transform(X)

df["x"] = coordinates[:, 0]
df["y"] = coordinates[:, 1]

df.to_json(
    OUTPUT_DIR / "cluster_visualization.json",
    orient="records",
    indent=2
)

# Generate cluster visualization
plt.figure(figsize=(12, 8))

for cluster_id in sorted(df["cluster"].unique()):

    group = df[df["cluster"] == cluster_id]

    plt.scatter(
        group["x"],
        group["y"],
        label=f"Cluster {cluster_id}",
        s=65,
        alpha=0.8
    )

plt.title("AI-Based Product Clustering")
plt.xlabel("Principal Component 1")
plt.ylabel("Principal Component 2")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "product_clusters.png",
    dpi=200
)

plt.close()

# Save research summary
summary = {
    "totalProducts": len(products),
    "embeddingDimensions": int(X.shape[1]),
    "algorithm": "K-Means",
    "selectedClusters": int(best_k),
    "silhouetteScore": float(best_score),
    "pcaExplainedVariance": float(
        pca.explained_variance_ratio_.sum()
    )
}

with open(
        OUTPUT_DIR / "clustering_summary.json",
        "w",
        encoding="utf-8"
) as file:
    json.dump(summary, file, indent=2)

print("\n===== COMPLETED =====")
print("All clustering results saved to:", OUTPUT_DIR)
