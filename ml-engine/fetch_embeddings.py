
import json
from pathlib import Path
from urllib.request import urlopen

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

API_URL = "http://localhost:8080/api/vector/products"

print("Fetching product embeddings...")

with urlopen(API_URL, timeout=60) as response:
    products = json.load(response)

if not isinstance(products, list):
    raise ValueError("Expected a list of products from the API.")

output_file = DATA_DIR / "product_embeddings.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(products, file, indent=2)

print("Total embedding records:", len(products))

if products:
    print("Available fields:", list(products[0].keys()))

print("Data saved to:", output_file)
