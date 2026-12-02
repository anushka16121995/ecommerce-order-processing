
package com.example.ecommerce.assistant;

import com.example.ecommerce.product.Product;
import com.example.ecommerce.product.ProductRepository;
import com.example.ecommerce.vector.EmbeddingGenerator;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DriverManagerDataSource;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class ShoppingAssistantService {

    private static final Logger logger =
            LoggerFactory.getLogger(
                    ShoppingAssistantService.class
            );

    private final ProductRepository productRepository;
    private final EmbeddingGenerator embeddingGenerator;
    private final JdbcTemplate jdbcTemplate;

    public ShoppingAssistantService(
            ProductRepository productRepository,
            EmbeddingGenerator embeddingGenerator,

            @Value("${app.postgres.datasource.url}")
            String url,

            @Value("${app.postgres.datasource.username}")
            String username,

            @Value("${app.postgres.datasource.password}")
            String password
    ) {

        this.productRepository = productRepository;
        this.embeddingGenerator = embeddingGenerator;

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


    public List<ShoppingAssistantResponse> search(
            ShoppingAssistantRequest request
    ) {

        // STEP 1: Read customer requirements

        String query = request.query().trim();

        BigDecimal maxBudget = request.maxBudget();

        int limit = request.limit() == null
                ? 6
                : request.limit();


        // STEP 2: Generate query embedding

        String queryEmbedding =
                embeddingGenerator.generate(query);


        // STEP 3: Search PostgreSQL product embeddings

        String sql = """
                SELECT
                    pe.product_id,
                    pe.product_name,
                    pe.embedding <=> CAST(? AS vector)
                        AS distance,
                    pc.cluster_name
                FROM product_embeddings pe
                LEFT JOIN product_clusters pc
                    ON pe.product_id = pc.product_id
                ORDER BY distance ASC
                """;

        List<VectorMatch> matches = jdbcTemplate.query(
                sql,
                (rs, rowNum) -> new VectorMatch(
                        rs.getLong("product_id"),
                        rs.getString("product_name"),
                        rs.getDouble("distance"),
                        rs.getString("cluster_name")
                ),
                queryEmbedding
        );


        // STEP 4: Retrieve current products from MySQL

        Map<Long, Product> productMap = new HashMap<>();

        for (Product product : productRepository.findAll()) {

            productMap.put(
                    product.getId(),
                    product
            );
        }


        // STEP 5: Prepare recommendations

        List<ShoppingAssistantResponse> results =
                new ArrayList<>();

        for (VectorMatch match : matches) {

            Product product =
                    productMap.get(match.productId());


            // Skip products that no longer exist

            if (product == null) {
                continue;
            }


            // Validate product name

            String productName = product.getName();

            if (productName == null ||
                    productName.isBlank()) {

                logger.warn(
                        "Skipping product {}: missing name",
                        product.getId()
                );

                continue;
            }


            // Exclude technical test products

            if (productName.equalsIgnoreCase(
                    "Temporary Test product"
            ) || productName.equalsIgnoreCase(
                    "Kafka Retry Test Product"
            )) {
                continue;
            }


            // STEP 6: Safely validate stock quantity

            Integer stockQuantity =
                    product.getStockQuantity();

            if (stockQuantity == null) {

                logger.warn(
                        "Skipping product {} ({}): "
                                + "stock quantity is NULL",
                        product.getId(),
                        productName
                );

                continue;
            }

            if (stockQuantity <= 0) {
                continue;
            }


            // STEP 7: Safely validate product price

            BigDecimal price = product.getPrice();

            if (price == null ||
                    price.compareTo(BigDecimal.ZERO) < 0) {

                logger.warn(
                        "Skipping product {} ({}): "
                                + "invalid product price",
                        product.getId(),
                        productName
                );

                continue;
            }


            // Apply customer budget

            if (maxBudget != null &&
                    price.compareTo(maxBudget) > 0) {

                continue;
            }


            // STEP 8: Safely retrieve description

            String description =
                    product.getDescription();

            if (description == null) {
                description = "";
            }


            // STEP 9: Generate recommendation explanation

            StringBuilder reason = new StringBuilder();

            reason.append(
                    "Selected based on semantic similarity "
                            + "to your shopping requirements."
            );

            if (match.clusterName() != null) {

                reason.append(" Belongs to the ")
                        .append(match.clusterName())
                        .append(" product group.");
            }

            if (maxBudget != null) {

                reason.append(" Within your budget of $")
                        .append(maxBudget.toPlainString())
                        .append(".");
            }

            reason.append(" Currently in stock.");


            // STEP 10: Build recommendation response

            ShoppingAssistantResponse response =
                    new ShoppingAssistantResponse(

                            product.getId(),
                            productName,
                            description,
                            price,
                            stockQuantity,
                            match.distance(),
                            match.clusterName(),
                            reason.toString()
                    );

            results.add(response);


            // Stop after collecting requested results

            if (results.size() >= limit) {
                break;
            }
        }

        logger.info(
                "Shopping assistant returned {} recommendations",
                results.size()
        );

        return results;
    }


    private record VectorMatch(
            Long productId,
            String productName,
            Double distance,
            String clusterName
    ) {
    }
}
