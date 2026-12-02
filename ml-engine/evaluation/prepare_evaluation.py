
import json
from pathlib import Path
from urllib.request import urlopen

import pandas as pd


BASE_URL = "http://localhost:8080"

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "output" / "evaluation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

LIMIT = 8


def fetch(endpoint):

    with urlopen(
            BASE_URL + endpoint,
            timeout=60
    ) as response:

        return json.load(response)


print("===== PREPARING RESEARCH DATASET =====")

products = fetch("/api/products")
users = fetch("/api/users")
orders = fetch("/api/orders")
clusters = fetch("/api/clusters")


# Exclude invalid and technical test products

valid_products = []

for product in products:

    name = product.get("name") or ""
    price = product.get("price")
    stock = product.get("stockQuantity")

    if name.strip().lower() in {
        "temporary test product",
        "kafka retry test product"
    }:
        continue

    if not name.strip():
        continue

    if price is None or float(price) < 0:
        continue

    if stock is None or stock <= 0:
        continue

    valid_products.append(product)


valid_ids = {
    int(product["id"])
    for product in valid_products
}


print("Total catalog products:", len(products))
print("Valid available products:", len(valid_products))
print("Total customers:", len(users))
print("Total orders:", len(orders))
print("Total clusters:", len(clusters))


# Identify customers with ordering history

active_user_ids = {
    int(order["userId"])
    for order in orders
    if order.get("userId") is not None
}


evaluation_users = [
    user for user in users
    if int(user["id"]) in active_user_ids
]


print("\n===== EVALUATION CUSTOMERS =====")

all_recommendations = []
customer_summaries = []


for user in evaluation_users:

    user_id = int(user["id"])

    print(f"\nCustomer ID: {user_id}")

    original = fetch(
        f"/api/recommendations/users/"
        f"{user_id}?limit={LIMIT}"
    )

    adaptive = fetch(
        f"/api/adaptive/users/"
        f"{user_id}?limit={LIMIT}"
    )

    feedback = fetch(
        f"/api/feedback/users/{user_id}"
    )

    profile = fetch(
        f"/api/adaptive/users/{user_id}/profile"
    )

    purchased_ids = set()

    for order in orders:

        if order.get("userId") is None:
            continue

        if int(order["userId"]) != user_id:
            continue

        for item in order.get("items", []):

            product_id = item.get("productId")

            if product_id is not None:
                purchased_ids.add(int(product_id))


    liked_ids = {
        int(item["productId"])
        for item in feedback
        if item.get("feedbackType") == "LIKE"
    }

    disliked_ids = {
        int(item["productId"])
        for item in feedback
        if item.get("feedbackType") == "DISLIKE"
    }


    # Capture both recommendation algorithms

    for algorithm, results in [
        ("Original AI", original),
        ("Adaptive AI", adaptive)
    ]:

        for rank, item in enumerate(results, start=1):

            product_id = int(item["productId"])

            all_recommendations.append({
                "userId": user_id,
                "algorithm": algorithm,
                "rank": rank,
                "productId": product_id,
                "productName": item.get("productName"),
                "price": item.get("price"),
                "validAvailableProduct":
                    product_id in valid_ids
            })


    customer_summaries.append({
        "userId": user_id,
        "purchasedProductIds": sorted(purchased_ids),
        "likedProductIds": sorted(liked_ids),
        "dislikedProductIds": sorted(disliked_ids),
        "originalRecommendations": len(original),
        "adaptiveRecommendations": len(adaptive),
        "profile": profile
    })

    print("Purchased products:", len(purchased_ids))
    print("Liked products:", len(liked_ids))
    print("Disliked products:", len(disliked_ids))
    print("Original recommendations:", len(original))
    print("Adaptive recommendations:", len(adaptive))


# Save the available product catalog

pd.DataFrame(valid_products).to_csv(
    OUTPUT_DIR / "evaluation_products.csv",
    index=False
)


# Save recommendation results

pd.DataFrame(
    all_recommendations,
    columns=[
        "userId",
        "algorithm",
        "rank",
        "productId",
        "productName",
        "price",
        "validAvailableProduct"
    ]
).to_csv(
    OUTPUT_DIR / "recommendation_snapshot.csv",
    index=False
)


# Save customer research profiles

with open(
        OUTPUT_DIR / "evaluation_customers.json",
        "w",
        encoding="utf-8"
) as file:

    json.dump(
        customer_summaries,
        file,
        indent=2
    )


print("\n===== DATASET SUMMARY =====")

print("Evaluation customers:", len(evaluation_users))
print("Available products:", len(valid_products))
print("Recommendation records:", len(all_recommendations))

print("\nResearch dataset saved to:")
print(OUTPUT_DIR)
