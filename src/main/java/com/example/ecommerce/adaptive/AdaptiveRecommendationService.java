
package com.example.ecommerce.adaptive;

import com.example.ecommerce.exception.ResourceNotFoundException;
import com.example.ecommerce.feedback.FeedbackType;
import com.example.ecommerce.feedback.ProductFeedback;
import com.example.ecommerce.feedback.ProductFeedbackRepository;
import com.example.ecommerce.order.OrderRepository;
import com.example.ecommerce.product.Product;
import com.example.ecommerce.product.ProductRepository;
import com.example.ecommerce.user.UserRepository;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import javax.sql.DataSource;
import java.math.BigDecimal;
import java.util.*;

@Service
public class AdaptiveRecommendationService {

    private final OrderRepository orderRepository;
    private final ProductRepository productRepository;
    private final ProductFeedbackRepository feedbackRepository;
    private final UserRepository userRepository;
    private final JdbcTemplate jdbcTemplate;

    private static final double PURCHASE_WEIGHT = 0.40;
    private static final double LIKE_WEIGHT = 0.35;
    private static final double CLUSTER_WEIGHT = 0.15;
    private static final double DISLIKE_WEIGHT = 0.10;


    public AdaptiveRecommendationService(
            OrderRepository orderRepository,
            ProductRepository productRepository,
            ProductFeedbackRepository feedbackRepository,
            UserRepository userRepository,

            @Qualifier("postgresDataSource")
            DataSource postgresDataSource
    ) {

        this.orderRepository = orderRepository;
        this.productRepository = productRepository;
        this.feedbackRepository = feedbackRepository;
        this.userRepository = userRepository;

        this.jdbcTemplate =
                new JdbcTemplate(postgresDataSource);
    }


    // Generate adaptive recommendations

    public List<AdaptiveRecommendationResponse>
    getRecommendations(Long userId, int limit) {

        validateUser(userId);

        // STEP 1: Retrieve purchase history

        Set<Long> purchasedIds = new HashSet<>(
                orderRepository
                        .findPurchasedProductIdsByUserId(userId)
        );


        // STEP 2: Retrieve customer feedback

        Set<Long> likedIds =
                getFeedbackIds(userId, FeedbackType.LIKE);

        Set<Long> dislikedIds =
                getFeedbackIds(userId, FeedbackType.DISLIKE);


        // STEP 3: Retrieve product embeddings and clusters

        Map<Long, VectorProduct> vectors =
                loadVectorProducts();


        // STEP 4: Retrieve actual products from MySQL

        Map<Long, Product> products = new HashMap<>();

        for (Product product : productRepository.findAll()) {

            if (isValidProduct(product)) {

                products.put(product.getId(), product);
            }
        }

        // Remove unavailable or invalid reference products

        vectors.keySet().retainAll(products.keySet());


        // STEP 5: Build customer preference vectors

        double[] purchaseVector =
                calculateAverageVector(
                        purchasedIds,
                        vectors
                );

        double[] likedVector =
                calculateAverageVector(
                        likedIds,
                        vectors
                );

        double[] dislikedVector =
                calculateAverageVector(
                        dislikedIds,
                        vectors
                );


        // STEP 6: Calculate preferred product clusters

        Map<String, Double> clusterPreferences =
                calculateClusterPreferences(
                        purchasedIds,
                        likedIds,
                        dislikedIds,
                        vectors
                );


        // No positive or negative preference information yet

        if (purchaseVector == null
                && likedVector == null
                && dislikedVector == null) {

            return List.of();
        }


        // STEP 7: Score each available product

        List<AdaptiveRecommendationResponse> results =
                new ArrayList<>();

        for (VectorProduct candidate : vectors.values()) {

            Long productId = candidate.productId();

            Product product = products.get(productId);

            if (product == null) {
                continue;
            }

            // Exclude products already purchased

            if (purchasedIds.contains(productId)) {
                continue;
            }

            // Exclude products explicitly liked or disliked

            if (likedIds.contains(productId)
                    || dislikedIds.contains(productId)) {

                continue;
            }

            // Safely check available inventory

            Integer stock = product.getStockQuantity();

            if (stock == null || stock <= 0) {
                continue;
            }


            // Calculate individual similarity scores

            double purchaseSimilarity =
                    cosineSimilarity(
                            candidate.embedding(),
                            purchaseVector
                    );

            double likedSimilarity =
                    cosineSimilarity(
                            candidate.embedding(),
                            likedVector
                    );

            double dislikedSimilarity =
                    cosineSimilarity(
                            candidate.embedding(),
                            dislikedVector
                    );

            double clusterPreference =
                    candidate.clusterName() == null
                            ? 0.0
                            : clusterPreferences.getOrDefault(
                            candidate.clusterName(),
                            0.0
                    );


            // STEP 8: Calculate final weighted score

            double score =
                    PURCHASE_WEIGHT * purchaseSimilarity
                            + LIKE_WEIGHT * likedSimilarity
                            + CLUSTER_WEIGHT * clusterPreference
                            - DISLIKE_WEIGHT * dislikedSimilarity;


            // STEP 9: Generate recommendation explanations

            List<String> reasons = new ArrayList<>();

            if (purchaseSimilarity >= 0.30) {

                reasons.add(
                        "Related to products you previously purchased."
                );
            }

            if (likedSimilarity >= 0.30) {

                reasons.add(
                        "Similar to products you marked as interested."
                );
            }

            if (clusterPreference > 0) {

                reasons.add(
                        "Matches your interest in "
                                + candidate.clusterName()
                                + "."
                );
            }

            if (dislikedSimilarity >= 0.30) {

                reasons.add(
                        "Ranking adjusted using your previous feedback."
                );
            }

            if (reasons.isEmpty()) {

                reasons.add(
                        "Selected using your current shopping preferences."
                );
            }

            reasons.add("Currently in stock.");


            // STEP 10: Prepare the API response

            results.add(
                    new AdaptiveRecommendationResponse(

                            productId,
                            product.getName(),

                            product.getDescription() == null
                                    ? ""
                                    : product.getDescription(),

                            product.getPrice(),
                            stock,
                            candidate.clusterName(),

                            purchaseSimilarity,
                            likedSimilarity,
                            clusterPreference,
                            dislikedSimilarity,

                            score,
                            reasons
                    )
            );
        }


        // STEP 11: Rank products from highest to lowest score

        return results.stream()
                .sorted(
                        Comparator.comparingDouble(
                                        AdaptiveRecommendationResponse
                                                ::recommendationScore
                                )
                                .reversed()
                                .thenComparing(
                                        AdaptiveRecommendationResponse
                                                ::productId
                                )
                )
                .limit(limit)
                .toList();
    }


    // Retrieve the customer's shopping profile

    public CustomerPreferenceProfile getProfile(Long userId) {

        validateUser(userId);

        Set<Long> purchasedIds = new HashSet<>(
                orderRepository
                        .findPurchasedProductIdsByUserId(userId)
        );

        Set<Long> likedIds =
                getFeedbackIds(userId, FeedbackType.LIKE);

        Set<Long> dislikedIds =
                getFeedbackIds(userId, FeedbackType.DISLIKE);

        Map<Long, VectorProduct> vectors =
                loadVectorProducts();

        Map<String, Double> preferences =
                calculateClusterPreferences(
                        purchasedIds,
                        likedIds,
                        dislikedIds,
                        vectors
                );

        List<String> favoriteClusters =
                preferences.entrySet()
                        .stream()
                        .filter(entry -> entry.getValue() > 0)
                        .sorted(
                                Map.Entry
                                        .<String, Double>
                                                comparingByValue()
                                        .reversed()
                        )
                        .limit(3)
                        .map(Map.Entry::getKey)
                        .toList();

        return new CustomerPreferenceProfile(
                userId,
                purchasedIds.size(),
                likedIds.size(),
                dislikedIds.size(),
                favoriteClusters,
                preferences
        );
    }


    // Retrieve liked or disliked product IDs

    private Set<Long> getFeedbackIds(
            Long userId,
            FeedbackType type
    ) {

        Set<Long> ids = new HashSet<>();

        List<ProductFeedback> feedback =
                feedbackRepository
                        .findByUserIdAndFeedbackType(
                                userId,
                                type
                        );

        for (ProductFeedback item : feedback) {

            ids.add(item.getProductId());
        }

        return ids;
    }


    // Load embeddings and cluster assignments

    private Map<Long, VectorProduct> loadVectorProducts() {

        String sql = """
                SELECT
                    pe.product_id,
                    pe.embedding::text AS embedding,
                    pc.cluster_name
                FROM product_embeddings pe
                LEFT JOIN product_clusters pc
                    ON pe.product_id = pc.product_id
                """;

        List<VectorProduct> rows =
                jdbcTemplate.query(
                        sql,
                        (rs, rowNum) -> new VectorProduct(
                                rs.getLong("product_id"),
                                parseVector(
                                        rs.getString("embedding")
                                ),
                                rs.getString("cluster_name")
                        )
                );

        Map<Long, VectorProduct> results =
                new HashMap<>();

        for (VectorProduct row : rows) {

            if (row.embedding() != null) {

                results.put(row.productId(), row);
            }
        }

        return results;
    }


    // Convert an embedding string into a numeric array

    private double[] parseVector(String text) {

        if (text == null || text.isBlank()) {
            return null;
        }

        try {

            String cleaned = text
                    .replace("[", "")
                    .replace("]", "");

            String[] parts = cleaned.split(",");

            if (parts.length != 768) {
                return null;
            }

            double[] vector =
                    new double[parts.length];

            double norm = 0;

            for (int i = 0; i < parts.length; i++) {

                vector[i] =
                        Double.parseDouble(parts[i].trim());

                if (!Double.isFinite(vector[i])) {
                    return null;
                }

                norm += vector[i] * vector[i];
            }

            return norm > 0 ? vector : null;

        } catch (NumberFormatException exception) {

            return null;
        }
    }


    // Calculate average embedding for customer preferences

    private double[] calculateAverageVector(
            Set<Long> productIds,
            Map<Long, VectorProduct> vectors
    ) {

        double[] average = null;

        int count = 0;

        for (Long productId : productIds) {

            VectorProduct product =
                    vectors.get(productId);

            if (product == null) {
                continue;
            }

            double[] embedding =
                    product.embedding();

            if (average == null) {

                average = new double[embedding.length];
            }

            if (average.length != embedding.length) {
                continue;
            }

            for (int i = 0; i < embedding.length; i++) {

                average[i] += embedding[i];
            }

            count++;
        }

        if (average == null || count == 0) {
            return null;
        }

        for (int i = 0; i < average.length; i++) {

            average[i] /= count;
        }

        return average;
    }


    // Calculate cosine similarity between two embeddings

    private double cosineSimilarity(
            double[] first,
            double[] second
    ) {

        if (first == null
                || second == null
                || first.length != second.length) {

            return 0.0;
        }

        double dotProduct = 0.0;

        double firstNorm = 0.0;

        double secondNorm = 0.0;

        for (int i = 0; i < first.length; i++) {

            dotProduct += first[i] * second[i];

            firstNorm += first[i] * first[i];

            secondNorm += second[i] * second[i];
        }

        if (firstNorm == 0 || secondNorm == 0) {
            return 0.0;
        }

        double similarity =
                dotProduct /
                        (
                                Math.sqrt(firstNorm)
                                        * Math.sqrt(secondNorm)
                        );

        // Keep positive similarity scores between 0 and 1

        return Math.max(
                0.0,
                Math.min(1.0, similarity)
        );
    }


    // Calculate the customer's preferred clusters

    private Map<String, Double> calculateClusterPreferences(
            Set<Long> purchasedIds,
            Set<Long> likedIds,
            Set<Long> dislikedIds,
            Map<Long, VectorProduct> vectors
    ) {

        Map<String, Double> preferences =
                new HashMap<>();

        addClusterWeights(
                preferences,
                purchasedIds,
                vectors,
                1.0
        );

        addClusterWeights(
                preferences,
                likedIds,
                vectors,
                2.0
        );

        addClusterWeights(
                preferences,
                dislikedIds,
                vectors,
                -2.0
        );

        // Negative preferences do not receive a cluster boost

        preferences.replaceAll(
                (name, value) -> Math.max(0.0, value)
        );

        double total = preferences.values()
                .stream()
                .mapToDouble(Double::doubleValue)
                .sum();

        if (total > 0) {

            preferences.replaceAll(
                    (name, value) -> value / total
            );
        }

        return preferences;
    }


    private void addClusterWeights(
            Map<String, Double> preferences,
            Set<Long> productIds,
            Map<Long, VectorProduct> vectors,
            double weight
    ) {

        for (Long productId : productIds) {

            VectorProduct product =
                    vectors.get(productId);

            if (product == null
                    || product.clusterName() == null) {

                continue;
            }

            preferences.merge(
                    product.clusterName(),
                    weight,
                    Double::sum
            );
        }
    }


    // Validate product data

    private boolean isValidProduct(Product product) {

        if (product.getName() == null
                || product.getName().isBlank()
                || product.getPrice() == null
                || product.getPrice()
                .compareTo(BigDecimal.ZERO) < 0) {

            return false;
        }

        String name =
                product.getName().trim();

        return !name.equalsIgnoreCase(
                "Temporary Test product"
        ) && !name.equalsIgnoreCase(
                "Kafka Retry Test Product"
        );
    }


    // Validate that the customer exists

    private void validateUser(Long userId) {

        if (!userRepository.existsById(userId)) {

            throw new ResourceNotFoundException(
                    "User not found: " + userId
            );
        }
    }


    private record VectorProduct(
            Long productId,
            double[] embedding,
            String clusterName
    ) {
    }
}
