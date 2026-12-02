
# ShopSphere — AI-Powered E-Commerce Order Processing System

ShopSphere is a full-stack academic research prototype that combines
event-driven e-commerce order processing with semantic product search,
machine learning-based product clustering, and adaptive recommendations.

The system integrates customer purchase history and real-time feedback
to personalize product recommendations without requiring additional
purchases or model retraining.

## Key Features

### E-Commerce
- Product and customer management
- Product search, filtering, sorting and pagination
- Shopping cart and checkout
- Inventory management and transaction handling
- Customer order history
- Asynchronous order event processing

### Artificial Intelligence and Machine Learning
- Semantic product embeddings using Ollama
- PostgreSQL pgvector similarity search
- Similar product recommendations
- Purchase-history-based personalized recommendations
- K-Means product clustering
- Natural-language AI Shopping Assistant
- Real-time customer likes and dislikes
- Adaptive recommendation ranking
- Dynamic customer preference profiles
- Explainable recommendation results

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Java 17, Spring Boot 3.5.5 |
| Frontend | Angular, TypeScript, HTML, SCSS |
| Transactional Database | MySQL 8.4 |
| Vector Database | PostgreSQL 16, pgvector |
| Event Streaming | Apache Kafka 4.3.1 |
| AI Embeddings | Ollama, nomic-embed-text |
| Machine Learning | Python, scikit-learn, NumPy, Pandas |
| Visualization | Matplotlib, PCA |
| Infrastructure | Docker |
| API Documentation | Swagger / OpenAPI |
| Testing | JUnit, Mockito, JaCoCo |
| Continuous Integration | GitHub Actions |
| Architecture Documentation | PlantUML |
| Build Tools | Maven, npm |

## System Architecture

```mermaid
flowchart TD
    U[Customer] --> A[Angular Storefront]
    A --> B[Spring Boot REST APIs]
    B --> M[(MySQL)]
    B --> P[(PostgreSQL and pgvector)]
    B --> K[Apache Kafka]
    B --> O[Ollama Embedding Model]
    K --> E[Event Consumers]
    E --> O
    E --> P
    ML[Python ML Engine] --> B
    ML --> P
    ML --> R[Research Evaluation]
```

Detailed editable architecture diagrams are available in
[docs/diagrams](docs/diagrams/).

## Research Objectives

1. Develop a functional e-commerce platform using Java and Spring Boot.
2. Integrate AI-based semantic product recommendations.
3. Identify related product groups using unsupervised machine learning.
4. Collect customer preferences through an interactive interface.
5. Adapt recommendations using purchase history and real-time feedback.
6. Evaluate recommendation relevance, diversity, responsiveness and
   API performance.

## Adaptive Recommendation Algorithm

The proposed recommendation engine combines four factors:

```text
Score = 0.40H + 0.35L + 0.15C - 0.10D
```

Where:

- H: Purchase-history similarity
- L: Liked-product similarity
- C: Product cluster preference
- D: Disliked-product similarity

The algorithm recalculates customer preferences and recommendation
scores whenever updated recommendations are requested.

These weights are experimental design parameters rather than
scientifically optimized values.

## Research Results

### Product Clustering

| Metric | Result |
|---|---:|
| Catalog products | 131 |
| Product embeddings | 130 |
| Embedding coverage | 99.24% |
| Embedding dimensions | 768 |
| Selected clusters | 9 |
| Silhouette score | 0.1653 |

![Product Clusters](docs/images/product_clusters.png)

![Silhouette Scores](docs/images/silhouette_scores.png)

### Recommendation Relevance

Three recommendation approaches were evaluated using a simulated
customer scenario.

| Metric | Traditional | Original AI | Adaptive AI |
|---|---:|---:|---:|
| Precision@8 | 50% | 87.5% | 100% |
| Pooled Recall@8 | 25% | 43.75% | 50% |
| Pooled NDCG@8 | 0.1831 | 0.5391 | 0.9438 |
| Highly relevant rate | 0% | 50% | 87.5% |

![Recommendation Comparison](docs/images/recommendation_comparison.png)

### API Performance

| API | Average Latency | P95 Latency | Success Rate |
|---|---:|---:|---:|
| Original Recommendations | 247.91 ms | 249.66 ms | 100% |
| Adaptive Recommendations | 99.79 ms | 166.33 ms | 100% |
| Shopping Assistant | 421.60 ms | 400.15 ms | 100% |

A total of 150 measured sequential API requests completed successfully.

The adaptive recommendation API demonstrated an observed average
latency reduction of approximately 59.75% compared with the original
recommendation API in the local benchmark.

![API Performance](docs/images/response_time_comparison.png)

### Recommendation Diversity

| Metric | Traditional | Original AI | Adaptive AI |
|---|---:|---:|---:|
| Unique clusters | 2 | 2 | 2 |
| Cluster entropy | 0.8113 | 1.0000 | 0.5436 |
| Dominant cluster share | 75% | 50% | 87.5% |

![Recommendation Diversity](docs/images/recommendation_diversity.png)

### Real-Time Feedback Impact

After submitting one LIKE preference for a gaming product:

- Gaming recommendations increased from 0 to 7.
- Seven of the eight recommended products were replaced.
- Gaming cluster preference increased from 0% to 40%.
- Jaccard dissimilarity reached 93.33%.
- Original customer feedback was restored after the experiment.

![Feedback Impact](docs/images/feedback_impact.png)

## Project Structure

```text
ecommerce-order-processing/
├── .github/workflows/
├── src/
│   ├── main/
│   │   ├── java/com/example/ecommerce/
│   │   └── resources/
│   └── test/
├── ecommerce-frontend/
│   ├── src/
│   └── public/
├── ml-engine/
│   ├── data/
│   ├── output/
│   └── evaluation/
├── docs/
│   ├── diagrams/
│   ├── images/
│   ├── screenshots/
│   ├── api-reference.md
│   ├── database.md
│   ├── setup.md
│   └── research-results.md
├── pom.xml
└── README.md
```

## Local Infrastructure

| Service | Port |
|---|---:|
| Angular | 4200 |
| Spring Boot | 8080 |
| MySQL | 3307 |
| PostgreSQL | 5432 |
| Kafka | 9092 |
| Kafka UI | 9200 |
| Ollama | 11434 |

## Running the Project

### Prerequisites

- Java 17
- Node.js 22.22.3 or compatible version
- Python 3.11
- Docker Desktop
- Ollama
- Git

### Start Existing Docker Containers

```powershell
docker start ecommerce-mysql ecommerce-postgres
docker start lost-found-kafka lost-found-kafka-ui
docker ps
```

These commands assume the local containers have already been created
and configured.

### Prepare the Ollama Model

```powershell
ollama pull nomic-embed-text
ollama list
```

Ensure the Ollama service is running.

### Start the Spring Boot Backend

From the project root:

```powershell
.\mvnw.cmd spring-boot:run
```

Swagger UI:

http://localhost:8080/swagger-ui/index.html

### Start the Angular Frontend

Open a separate terminal:

```powershell
cd ecommerce-frontend
npm ci
npx ng serve --proxy-config proxy.conf.json
```

Application:

http://localhost:4200

### Run the Python ML Engine

Open a separate terminal from the project root:

```powershell
cd ml-engine
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Generate and evaluate product clusters:

```powershell
python fetch_embeddings.py
python validate_embeddings.py
python cluster_products.py
python store_clusters.py
```

See the detailed setup documentation for database initialization
and application configuration.

## Testing and Continuous Integration

Run backend tests:

```powershell
.\mvnw.cmd clean verify
```

Open the JaCoCo report:

```powershell
Invoke-Item target/site/jacoco/index.html
```

Build the frontend:

```powershell
cd ecommerce-frontend
npm run build
```

GitHub Actions automatically executes:

- Java backend compilation and testing
- Angular dependency installation
- Angular production build
- Backend and frontend artifact generation

The existing automated Java test suite contains six passing tests.
Continuous deployment is not configured.

## Documentation

| Document | Description |
|---|---|
| [Documentation Index](docs/README.md) | Complete documentation overview |
| [System Architecture](docs/diagrams/system-architecture.puml) | Overall architecture |
| [Database ER Diagram](docs/diagrams/database-erd.puml) | Database relationships |
| [Order Processing](docs/diagrams/order-processing-sequence.puml) | Order transaction workflow |
| [Kafka Event Flow](docs/diagrams/kafka-event-flow.puml) | Event-driven processing |
| [Product Embeddings](docs/diagrams/product-embedding-flow.puml) | Embedding generation |
| [Product Clustering](docs/diagrams/product-clustering-flow.puml) | Machine learning workflow |
| [Personalized Recommendations](docs/diagrams/personalized-recommendation.puml) | Purchase-based ranking |
| [Adaptive Recommendations](docs/diagrams/adaptive-recommendation.puml) | Feedback-based ranking |
| [Shopping Assistant](docs/diagrams/shopping-assistant-flow.puml) | Semantic product search |
| [Customer Feedback](docs/diagrams/customer-feedback-sequence.puml) | Real-time adaptation |
| [Research Evaluation](docs/diagrams/research-evaluation-flow.puml) | Experimental methodology |
| [CI Pipeline](docs/diagrams/ci-pipeline.puml) | Automated builds |
| [API Reference](docs/api-reference.md) | REST API documentation |
| [Database Documentation](docs/database.md) | Database schemas |
| [Setup Guide](docs/setup.md) | Local execution instructions |
| [Research Results](docs/research-results.md) | Experimental findings |

## Research Limitations

- Recommendation relevance was evaluated using one simulated customer
  and synthetic, non-blinded relevance judgments.
- Recall and NDCG were calculated using pooled relevance judgments.
- The silhouette score indicates relatively weak cluster separation.
- Adaptive personalization reduced recommendation diversity.
- Performance testing used sequential local API requests.
- Production-scale performance and real customer satisfaction have
  not been established.
- Automated test coverage remains limited.

## Future Enhancements

- Larger customer datasets and independent relevance evaluations
- Recommendation weight optimization
- Improved clustering quality
- Diversity-aware recommendation ranking
- Spring Security and JWT authentication
- Secure credential management
- SonarQube and dependency vulnerability scanning
- Expanded automated test coverage
- Production deployment and scalability testing

## Project Status

Functional academic research prototype.

The core application, AI recommendation system, research experiments
and continuous integration pipeline have been implemented and tested.

This project is intended for academic research and demonstration,
rather than production commercial deployment.


# Future Enhancements

ShopSphere is currently a functional academic research prototype.
The following enhancements have been deferred and are not claimed
as completed functionality.

## Security

- Spring Security integration
- JWT authentication and authorization
- Customer registration and login
- BCrypt password hashing
- Role-based access control (RBAC)
- Protected REST API endpoints
- Secure credential management
- Environment-based configuration
- API rate limiting
- OWASP dependency vulnerability scanning
- Angular dependency vulnerability scanning
- Checkmarx or equivalent static security analysis

## Code Quality and Testing

- SonarQube static code analysis
- Improved JaCoCo code coverage
- Additional JUnit and Mockito tests
- Integration testing
- Kafka integration testing
- Angular automated testing
- End-to-end application testing
- Automated quality gates

## DevOps and Deployment

- Complete application Dockerization
- Docker Compose configuration
- Automated security scanning in GitHub Actions
- Automated deployment (CD)
- Cloud deployment
- Application monitoring and observability
- Centralized logging
- Performance and concurrent load testing

## AI and Machine Learning

- Larger customer and product datasets
- Independent customer relevance judgments
- Recommendation weight optimization
- Improved product clustering
- Alternative clustering algorithm evaluation
- Diversity-aware recommendation ranking
- Hybrid recommendation algorithms
- Cold-start recommendation strategies
- Real customer satisfaction evaluation
- Continuous recommendation quality monitoring

## E-Commerce Enhancements

- Unique product images
- Wishlist functionality
- Payment gateway integration
- Product ratings and reviews
- Administrator dashboard
- Advanced order tracking

## Current Testing Baseline

- Six automated Java tests passing
- JaCoCo instruction coverage: 7%
- JaCoCo branch coverage: 0%
- Angular production build successful
- GitHub Actions backend and frontend jobs successful
- 150 successful sequential API benchmark requests

The deferred enhancements are intended for future development
and production readiness.
