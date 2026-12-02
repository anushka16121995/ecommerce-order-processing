
package com.example.ecommerce.cluster;

import com.example.ecommerce.exception.ResourceNotFoundException;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DriverManagerDataSource;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class ClusterService {

    private final JdbcTemplate jdbcTemplate;

    public ClusterService(
            @Value("${app.postgres.datasource.url}")
            String url,

            @Value("${app.postgres.datasource.username}")
            String username,

            @Value("${app.postgres.datasource.password}")
            String password
    ) {

        DriverManagerDataSource dataSource =
                new DriverManagerDataSource();

        dataSource.setDriverClassName(
                "org.postgresql.Driver"
        );

        dataSource.setUrl(url);
        dataSource.setUsername(username);
        dataSource.setPassword(password);

        this.jdbcTemplate = new JdbcTemplate(dataSource);
    }

    // Retrieve all cluster summaries
    public List<ClusterSummary> getAllClusters() {

        String sql = """
                SELECT
                    cluster_id,
                    cluster_name,
                    COUNT(*) AS product_count
                FROM product_clusters
                GROUP BY cluster_id, cluster_name
                ORDER BY cluster_id
                """;

        return jdbcTemplate.query(
                sql,
                (rs, rowNum) -> new ClusterSummary(
                        rs.getInt("cluster_id"),
                        rs.getString("cluster_name"),
                        rs.getLong("product_count")
                )
        );
    }

    // Retrieve products belonging to a cluster
    public List<ClusterProduct> getProductsByCluster(
            Integer clusterId
    ) {

        String sql = """
                SELECT
                    product_id,
                    product_name,
                    cluster_id,
                    cluster_name
                FROM product_clusters
                WHERE cluster_id = ?
                ORDER BY product_name
                """;

        return jdbcTemplate.query(
                sql,
                (rs, rowNum) -> new ClusterProduct(
                        rs.getLong("product_id"),
                        rs.getString("product_name"),
                        rs.getInt("cluster_id"),
                        rs.getString("cluster_name")
                ),
                clusterId
        );
    }

    // Find the cluster of an individual product
    public ClusterProduct getClusterByProduct(
            Long productId
    ) {

        String sql = """
                SELECT
                    product_id,
                    product_name,
                    cluster_id,
                    cluster_name
                FROM product_clusters
                WHERE product_id = ?
                """;

        List<ClusterProduct> results =
                jdbcTemplate.query(
                        sql,
                        (rs, rowNum) -> new ClusterProduct(
                                rs.getLong("product_id"),
                                rs.getString("product_name"),
                                rs.getInt("cluster_id"),
                                rs.getString("cluster_name")
                        ),
                        productId
                );

        if (results.isEmpty()) {

            throw new ResourceNotFoundException(
                    "No cluster found for product: "
                            + productId
            );
        }

        return results.get(0);
    }
}
