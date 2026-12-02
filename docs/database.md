# Database design

MySQL 8.4.11: ecommerce_db, host port 3307. Tables: users, products, orders, order_items, product_feedback and a legacy product_embeddings table without vectors. Orders reference users; order_items reference orders and products. Feedback has a unique (user_id, product_id) pair and LIKE/DISLIKE check, but no foreign keys.

PostgreSQL 16.15: ecommerce_vector_db, port 5432. The vector extension supports product_embeddings.embedding VECTOR(768). product_id is unique but nullable in embeddings; product_clusters uses product_id as primary key and indexes cluster_id. Cross-database links are logical, not enforced foreign keys.

Observed snapshot: 1 user, 131 products, 11 orders, 17 order items, 5 feedback records, 130 embeddings and 130 cluster assignments in 9 clusters.

See diagrams/database-erd.puml for editable ERD.
