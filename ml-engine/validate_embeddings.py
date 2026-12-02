
import json
from urllib.request import urlopen

BASE_URL = "http://localhost:8080"


def fetch_data(endpoint):
    with urlopen(BASE_URL + endpoint, timeout=60) as response:
        return json.load(response)


products = fetch_data("/api/products")
embeddings = fetch_data("/api/vector/products")

product_ids = {
    int(product["id"])
    for product in products
}

embedding_ids = {
    int(record["productId"])
    for record in embeddings
    if record.get("productId") is not None
}

missing_ids = product_ids - embedding_ids
orphan_ids = embedding_ids - product_ids

print("===== EMBEDDING VALIDATION =====")

print("Total catalog products:", len(product_ids))
print("Unique embedded products:", len(embedding_ids))

print("\n===== MISSING EMBEDDINGS =====")

for product in products:
    if int(product["id"]) in missing_ids:
        print(
            "Product ID:", product["id"],
            "| Name:", product["name"]
        )

if not missing_ids:
    print("No missing embeddings.")

print("\n===== ORPHAN EMBEDDINGS =====")

for product_id in sorted(orphan_ids):
    print("Product ID:", product_id)

if not orphan_ids:
    print("No orphan embeddings.")

matched = product_ids.intersection(embedding_ids)

coverage = (
    len(matched) / len(product_ids) * 100
    if product_ids else 0
)

print("\n===== SUMMARY =====")

print("Missing embeddings:", len(missing_ids))
print("Orphan embeddings:", len(orphan_ids))
print(f"Embedding coverage: {coverage:.2f}%")
