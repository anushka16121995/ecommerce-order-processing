
package com.example.ecommerce.cluster;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/clusters")
public class ClusterController {

    private final ClusterService clusterService;

    public ClusterController(
            ClusterService clusterService
    ) {
        this.clusterService = clusterService;
    }

    // GET /api/clusters
    @GetMapping
    public List<ClusterSummary> getAllClusters() {

        return clusterService.getAllClusters();
    }

    // GET /api/clusters/3/products
    @GetMapping("/{clusterId}/products")
    public List<ClusterProduct> getProductsByCluster(
            @PathVariable Integer clusterId
    ) {

        return clusterService.getProductsByCluster(
                clusterId
        );
    }

    // GET /api/clusters/products/17
    @GetMapping("/products/{productId}")
    public ClusterProduct getClusterByProduct(
            @PathVariable Long productId
    ) {

        return clusterService.getClusterByProduct(
                productId
        );
    }
}
