
package com.example.ecommerce.adaptive;

import java.math.BigDecimal;
import java.util.List;

public record AdaptiveRecommendationResponse(

        Long productId,
        String productName,
        String description,
        BigDecimal price,
        Integer stockQuantity,
        String clusterName,

        Double purchaseSimilarity,
        Double likedSimilarity,
        Double clusterPreference,
        Double dislikedSimilarity,

        Double recommendationScore,

        List<String> reasons

) {
}
