# Research results

| Metric | Traditional | Original AI | Adaptive AI |
|---|---:|---:|---:|
| Precision@8 | .50 | .875 | 1.00 |
| Pooled Recall@8 | .25 | .4375 | .50 |
| Pooled NDCG@8 | .1831 | .5391 | .9438 |
| Cluster entropy | .8113 | 1.0 | .5436 |

Mean latency: original 247.91 ms; adaptive 99.79 ms; assistant 421.60 ms. All 150 measured sequential requests succeeded. One temporary gaming LIKE replaced 7/8 recommendations; Jaccard dissimilarity was 93.33%. Feedback was restored. Clustering selected 9 clusters with silhouette 0.1653; coverage 130/131 (99.24%).

Limitations: one simulated customer, synthetic non-blinded labels, pooled relevance metrics, weak cluster separation, local sequential benchmarks. Adaptive ranking concentrated recommendations more heavily. No general superiority or production readiness is established.

![feedback_impact](images/feedback_impact.png)
![product_clusters](images/product_clusters.png)
![recommendation_comparison](images/recommendation_comparison.png)
![recommendation_diversity](images/recommendation_diversity.png)
![response_time_comparison](images/response_time_comparison.png)
![silhouette_scores](images/silhouette_scores.png)