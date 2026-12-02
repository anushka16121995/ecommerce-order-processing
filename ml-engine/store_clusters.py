
import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

CLUSTER_FILE = BASE_DIR / "output" / "product_clusters.json"


CLUSTER_NAMES = {
    0: "Laptops and Tablets",
    1: "Photography and Cameras",
    2: "Fitness and Wearables",
    3: "Phones and Accessories",
    4: "Smart Home",
    5: "Keyboards and Mice",
    6: "Gaming",
    7: "Desk Lighting",
    8: "Audio and Entertainment"
}


# Read the clustering results
with open(CLUSTER_FILE, "r", encoding="utf-8") as file:
    products = json.load(file)


if not isinstance(products, list) or not products:
    raise ValueError("No cluster assignments found.")


rows = []

for product in products:

    cluster_id = int(product["cluster"])

    rows.append((
        int(product["productId"]),
        product["productName"],
        cluster_id,
        CLUSTER_NAMES.get(
            cluster_id,
            f"Cluster {cluster_id}"
        )
    ))


print("===== STORING PRODUCT CLUSTERS =====")


# Connect to our existing PostgreSQL database
with psycopg.connect(
        host=os.getenv("POSTGRES_HOST"),
        port=os.getenv("POSTGRES_PORT"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        connect_timeout=10
) as connection:

    with connection.cursor() as cursor:

        # Create a new table for clustering results
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS product_clusters (
                                                                       product_id BIGINT PRIMARY KEY,
                                                                       product_name VARCHAR(255) NOT NULL,
                           cluster_id INTEGER NOT NULL,
                           cluster_name VARCHAR(150) NOT NULL,
                           updated_at TIMESTAMPTZ
                           NOT NULL DEFAULT CURRENT_TIMESTAMP
                           );
                       """)

        # Create an index for faster cluster searches
        cursor.execute("""
                       CREATE INDEX IF NOT EXISTS
                           idx_product_clusters_cluster_id
                           ON product_clusters(cluster_id);
                       """)

        # Remove previous clustering assignments
        cursor.execute("DELETE FROM product_clusters;")

        # Insert the latest clustering results
        cursor.executemany("""
                           INSERT INTO product_clusters (
                               product_id,
                               product_name,
                               cluster_id,
                               cluster_name
                           )
                           VALUES (%s, %s, %s, %s);
                           """, rows)

        # Verify stored results
        cursor.execute("""
                       SELECT
                           cluster_id,
                           cluster_name,
                           COUNT(*)
                       FROM product_clusters
                       GROUP BY cluster_id, cluster_name
                       ORDER BY cluster_id;
                       """)

        print("\n===== STORED CLUSTERS =====")

        for cluster_id, name, count in cursor.fetchall():

            print(
                f"Cluster {cluster_id}: "
                f"{name} - {count} products"
            )


print("\nTotal products stored:", len(rows))
print("Product clusters saved successfully.")
