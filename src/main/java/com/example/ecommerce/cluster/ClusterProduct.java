
package com.example.ecommerce.cluster;

public record ClusterProduct(
        Long productId,
        String productName,
        Integer clusterId,
        String clusterName
) {
}
