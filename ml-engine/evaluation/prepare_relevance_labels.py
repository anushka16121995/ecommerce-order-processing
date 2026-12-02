
import json
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output" / "evaluation"

recommendations = pd.read_csv(
    OUTPUT_DIR / "all_recommendations.csv"
)

products = pd.read_csv(
    OUTPUT_DIR / "evaluation_products.csv"
)

with open(
        OUTPUT_DIR / "evaluation_customers.json",
        encoding="utf-8"
) as file:
    customers = json.load(file)


rows = []

for customer in customers:

    user_id = customer["userId"]

    # Include every distinct recommended product
    # without revealing which algorithm selected it.

    candidates = recommendations[
        recommendations["userId"] == user_id
        ][["productId", "productName"]].drop_duplicates(
        subset=["productId"]
    )

    for _, candidate in candidates.iterrows():

        product_id = int(candidate["productId"])

        matching = products[
            products["id"] == product_id
            ]

        description = ""

        if not matching.empty:
            description = matching.iloc[0].get(
                "description",
                ""
            )

        rows.append({
            "userId": user_id,
            "productId": product_id,
            "productName": candidate["productName"],
            "description": description,
            "relevance": ""
        })


labels = pd.DataFrame(rows)

if labels.empty:
    raise ValueError(
        "No recommendations available for evaluation."
    )

# Shuffle product order to reduce ranking bias.

labels = labels.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

output_file = OUTPUT_DIR / "relevance_labels.csv"

if output_file.exists():
    raise FileExistsError(
        "relevance_labels.csv already exists. "
        "Preserving existing judgments."
    )

labels.to_csv(
    output_file,
    index=False
)

print("===== RELEVANCE DATASET =====")
print("Customers:", labels["userId"].nunique())
print("Products to evaluate:", len(labels))
print("\nFile saved to:", output_file)

print("\nRelevance scoring:")
print("0 = Not relevant")
print("1 = Somewhat relevant")
print("2 = Highly relevant")
print("\nAsk evaluators to complete the relevance column.")
