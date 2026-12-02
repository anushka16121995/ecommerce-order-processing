
import json
from pathlib import Path
from collections import Counter
from urllib.request import urlopen

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BASE_DIR.parent
OUTPUT_DIR = BASE_DIR / "output" / "evaluation"

LIMIT = 8

CATALOG_FILE = (
        PROJECT_DIR
        / "ecommerce-frontend"
        / "public"
        / "demo-products.json"
)


products = pd.read_csv(
    OUTPUT_DIR / "evaluation_products.csv"
)

with open(
        OUTPUT_DIR / "evaluation_customers.json",
        encoding="utf-8"
) as file:
    customers = json.load(file)

with open(
        CATALOG_FILE,
        encoding="utf-8"
) as file:
    catalog = json.load(file)


category_map = {
    item["name"].strip().lower(): item["category"]
    for item in catalog
}


# Identify categories without using AI

def get_category(name):

    name = str(name).strip().lower()

    # First use existing catalog categories

    if name in category_map:
        return category_map[name]

    # Rule-based fallback for older products

    if any(word in name for word in [
        "gaming", "gamepad", "controller", "console"
    ]):
        return "Gaming"

    if any(word in name for word in [
        "headphone", "earbud", "speaker",
        "audio", "microphone", "headset", "soundbar"
    ]):
        return "Audio"

    if any(word in name for word in [
        "laptop", "tablet", "notebook", "ipad"
    ]):
        return "Laptops & Tablets"

    if any(word in name for word in [
        "keyboard", "mouse", "trackpad"
    ]):
        return "Keyboards & Mice"

    if any(word in name for word in [
        "phone", "charger", "cable",
        "power bank", "screen protector"
    ]):
        return "Phones & Accessories"

    if any(word in name for word in [
        "camera", "lens", "tripod", "webcam"
    ]):
        return "Cameras"

    if any(word in name for word in [
        "smart home", "smart bulb", "smart plug",
        "thermostat", "doorbell", "router"
    ]):
        return "Smart Home"

    if any(word in name for word in [
        "fitness", "watch", "wearable",
        "tracker", "heart rate"
    ]):
        return "Fitness & Wearables"

    return "Other"


products["category"] = products["name"].apply(
    get_category
)


# Retrieve the complete product catalog

with urlopen(
        "http://localhost:8080/api/products",
        timeout=60
) as response:
    all_products = json.load(response)


product_categories = {
    int(product["id"]): get_category(
        product.get("name") or ""
    )
    for product in all_products
}


results = []

print("===== TRADITIONAL RECOMMENDATIONS =====")


for customer in customers:

    user_id = customer["userId"]

    purchased_ids = set(
        customer["purchasedProductIds"]
    )

    category_counts = Counter()

    print(f"\nCustomer ID: {user_id}")

    print("\nPurchased product categories:")

    for product_id in sorted(purchased_ids):

        category = product_categories.get(
            product_id
        )

        if category is not None:

            category_counts[category] += 1

            print(
                "Product ID:", product_id,
                "| Category:", category
            )

    print(
        "\nCategory preferences:",
        dict(category_counts)
    )

    candidates = products[
        ~products["id"].isin(purchased_ids)
    ].copy()

    candidates["categoryScore"] = (
        candidates["category"].apply(
            lambda category:
            category_counts.get(category, 0)
        )
    )

    candidates = candidates.sort_values(
        ["categoryScore", "id"],
        ascending=[False, True]
    ).head(LIMIT)

    print("\nRecommended products:")

    for rank, (_, product) in enumerate(
            candidates.iterrows(),
            start=1
    ):

        results.append({
            "userId": user_id,
            "algorithm": "Traditional",
            "rank": rank,
            "productId": int(product["id"]),
            "productName": product["name"],
            "price": float(product["price"]),
            "validAvailableProduct": True
        })

        print(
            rank,
            product["name"],
            "| Category:", product["category"],
            "| Score:", product["categoryScore"]
        )


baseline = pd.DataFrame(
    results,
    columns=[
        "userId",
        "algorithm",
        "rank",
        "productId",
        "productName",
        "price",
        "validAvailableProduct"
    ]
)

baseline.to_csv(
    OUTPUT_DIR / "traditional_recommendations.csv",
    index=False
)


existing = pd.read_csv(
    OUTPUT_DIR / "recommendation_snapshot.csv"
)

combined = pd.concat(
    [baseline, existing],
    ignore_index=True
)

combined.to_csv(
    OUTPUT_DIR / "all_recommendations.csv",
    index=False
)


print("\n===== SUMMARY =====")

print(
    combined.groupby("algorithm")
    .size()
    .to_string()
)

print("\nTraditional baseline completed.")
print("Results saved to:", OUTPUT_DIR)
