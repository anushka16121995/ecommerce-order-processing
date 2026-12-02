# REST API reference

Base URL: `http://localhost:8080`. Interactive documentation: `/swagger-ui/index.html`.

| Method | Path | Controller |
|---|---|---|
| GET | `/api/adaptive/users/{userId}` | AdaptiveRecommendationController |
| GET | `/api/adaptive/users/{userId}/profile` | AdaptiveRecommendationController |
| POST | `/api/assistant/search` | ShoppingAssistantController |
| GET | `/api/clusters` | ClusterController |
| GET | `/api/clusters/{clusterId}/products` | ClusterController |
| GET | `/api/clusters/products/{productId}` | ClusterController |
| POST | `/api/feedback` | ProductFeedbackController |
| GET | `/api/feedback/users/{userId}` | ProductFeedbackController |
| GET | `/api/feedback/users/{userId}/profile` | ProductFeedbackController |
| DELETE | `/api/feedback/users/{userId}/products/{productId}` | ProductFeedbackController |
| POST | `/api/orders` | OrderController |
| GET | `/api/orders/{id}` | OrderController |
| GET | `/api/orders` | OrderController |
| POST | `/api/products` | ProductController |
| GET | `/api/products` | ProductController |
| GET | `/api/products/{id}` | ProductController |
| PUT | `/api/products/{id}` | ProductController |
| DELETE | `/api/products/{id}` | ProductController |
| GET | `/api/recommendations/users/{userId}` | RecommendationController |
| POST | `/api/users` | UserController |
| GET | `/api/users` | UserController |
| GET | `/api/users/{id}` | UserController |
| GET | `/api/vector/products` | ProductEmbeddingController |
| GET | `/api/vector/products/{productId}/similar` | ProductEmbeddingController |
| POST | `/api/vector/products/{productId}/sync` | ProductEmbeddingController |
| POST | `/api/vector/products/sync-all` | ProductEmbeddingController |

Prototype APIs use explicit customer IDs; authentication is deferred.
