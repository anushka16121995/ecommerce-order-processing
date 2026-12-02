
package com.example.ecommerce.assistant;

import java.math.BigDecimal;

public record ShoppingAssistantResponse(

        Long productId,
        String productName,
        String description,
        BigDecimal price,
        Integer stockQuantity,
        Double distance,
        String clusterName,
        String reason

) {
}
