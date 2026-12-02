
import json
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


BASE_URL = "http://localhost:8080"

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output" / "evaluation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

USER_ID = 1
LIMIT = 8


def call_api(endpoint, method="GET", body=None):

    payload = None

    if body is not None:
        payload = json.dumps(body).encode("utf-8")

    request = Request(
        BASE_URL + endpoint,
        data=payload,
        method=method,
        headers={"Content-Type": "application/json"}
    )

    with urlopen(request, timeout=60) as response:

        raw = response.read()

        return json.loads(raw) if raw else None


def get_recommendations():

    return call_api(
        f"/api/adaptive/users/{USER_ID}?limit={LIMIT}"
    )


def get_profile():

    return call_api(
        f"/api/adaptive/users/{USER_ID}/profile"
    )


def print_recommendations(title, products):

    print("\n" + title)

    for rank, product in enumerate(products, start=1):

        print(
            rank,
            product["productName"],
            "| Cluster:", product.get("clusterName"),
            "| Score:",
            round(product["recommendationScore"], 4)
        )


print("===== REAL-TIME FEEDBACK EXPERIMENT =====")


# Capture existing customer preferences

existing_feedback = call_api(
    f"/api/feedback/users/{USER_ID}"
)

existing_ids = {
    int(item["productId"])
    for item in existing_feedback
}


# Capture recommendations before feedback

before = get_recommendations()
profile_before = get_profile()

print_recommendations(
    "BEFORE FEEDBACK",
    before
)


# Select an existing gaming product

gaming_products = call_api(
    "/api/clusters/6/products"
)

catalog = call_api("/api/products")

available_ids = {
    int(product["id"])
    for product in catalog
    if product.get("stockQuantity") is not None
       and product["stockQuantity"] > 0
       and product.get("price") is not None
}

candidates = [
    product for product in gaming_products
    if int(product["productId"]) not in existing_ids
       and int(product["productId"]) in available_ids
]

if not candidates:
    raise ValueError(
        "No suitable gaming product found."
    )

selected = sorted(
    candidates,
    key=lambda product: product["productId"]
)[0]

product_id = int(selected["productId"])

print("\nSelected feedback product:")
print(selected["productName"])
print("Product ID:", product_id)

print(
    "\nThis experiment temporarily adds LIKE feedback "
    "and removes it afterward."
)

confirmation = input(
    "Continue with temporary feedback? (yes/no): "
)

if confirmation.strip().lower() != "yes":
    raise SystemExit("Experiment cancelled.")


# Save a recovery snapshot

with open(
        OUTPUT_DIR / "feedback_experiment_backup.json",
        "w",
        encoding="utf-8"
) as file:

    json.dump({
        "userId": USER_ID,
        "temporaryProductId": product_id,
        "originalFeedback": existing_feedback
    }, file, indent=2)


# Temporarily submit feedback

try:

    call_api(
        "/api/feedback",
        method="POST",
        body={
            "userId": USER_ID,
            "productId": product_id,
            "feedbackType": "LIKE"
        }
    )

    print("\nLIKE feedback submitted.")

    after = get_recommendations()
    profile_after = get_profile()

    print_recommendations(
        "AFTER FEEDBACK",
        after
    )

finally:

    # Restore the original preference state

    call_api(
        f"/api/feedback/users/{USER_ID}"
        f"/products/{product_id}",
        method="DELETE"
    )

    print("\nTemporary feedback removed.")


# Compare recommendation lists

before_ids = {
    product["productId"]
    for product in before
}

after_ids = {
    product["productId"]
    for product in after
}

new_ids = after_ids - before_ids
removed_ids = before_ids - after_ids

union = before_ids | after_ids

overlap = (
    len(before_ids & after_ids) / len(union)
    if union else 1.0
)

before_gaming = sum(
    product.get("clusterName") == "Gaming"
    for product in before
)

after_gaming = sum(
    product.get("clusterName") == "Gaming"
    for product in after
)

summary = {
    "userId": USER_ID,
    "feedbackProduct": selected["productName"],
    "recommendationsBefore": len(before),
    "recommendationsAfter": len(after),
    "newProducts": len(new_ids),
    "removedProducts": len(removed_ids),
    "jaccardOverlap": overlap,
    "recommendationChangeRate": 1 - overlap,
    "gamingProductsBefore": before_gaming,
    "gamingProductsAfter": after_gaming,
    "gamingPreferenceBefore":
        profile_before["clusterPreferences"]
        .get("Gaming", 0),
    "gamingPreferenceAfter":
        profile_after["clusterPreferences"]
        .get("Gaming", 0)
}


# Verify restored feedback

restored_feedback = call_api(
    f"/api/feedback/users/{USER_ID}"
)

def feedback_state(rows):

    return {
        int(row["productId"]): row["feedbackType"]
        for row in rows
    }

summary["feedbackRestored"] = (
        feedback_state(restored_feedback)
        == feedback_state(existing_feedback)
)


# Save experiment results

with open(
        OUTPUT_DIR / "feedback_impact.json",
        "w",
        encoding="utf-8"
) as file:

    json.dump({
        "summary": summary,
        "before": before,
        "after": after,
        "profileBefore": profile_before,
        "profileAfter": profile_after
    }, file, indent=2)

pd.DataFrame([summary]).to_csv(
    OUTPUT_DIR / "feedback_impact.csv",
    index=False
)


# Generate comparison graph

plt.figure(figsize=(8, 5))

bars = plt.bar(
    ["Before feedback", "After feedback"],
    [before_gaming, after_gaming]
)

plt.bar_label(bars, padding=3)

plt.ylabel("Number of gaming recommendations")
plt.title("Impact of Real-Time Customer Feedback")
plt.ylim(0, LIMIT + 1)
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "feedback_impact.png",
    dpi=200
)

plt.close()


print("\n===== FINAL FEEDBACK IMPACT RESULTS =====")

for key, value in summary.items():

    print(key, ":", value)

print("\nResults saved to:", OUTPUT_DIR)
