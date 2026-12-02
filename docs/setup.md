# Local execution guide

For the existing Windows prototype, run from the repository root in PowerShell:

```powershell
docker start ecommerce-mysql ecommerce-postgres lost-found-kafka lost-found-kafka-ui
ollama pull nomic-embed-text
.\mvnw.cmd spring-boot:run
```

In another terminal:

```powershell
cd ecommerce-frontend
npm ci
npm start -- --proxy-config proxy.conf.json
```

Frontend: localhost:4200; API: localhost:8080; Kafka UI: localhost:9200. Java 17 and Node 22.22.3 (CI) are used. Ollama must be running locally on port 11434.

Python, from repository root:

```powershell
cd ml-engine
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python fetch_embeddings.py
python validate_embeddings.py
python cluster_products.py
python store_clusters.py
```

Existing containers are assumed. Original Docker creation commands and broker listener settings are not fully verified; this is not a clean-machine provisioning guide. Do not recreate existing databases or rerun cluster storage unless intended.
