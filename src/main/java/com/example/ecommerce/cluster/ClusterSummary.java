
package com.example.ecommerce.cluster;

public record ClusterSummary(
        Integer clusterId,
        String clusterName,
        Long productCount
) {
}
