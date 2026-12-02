
package com.example.ecommerce.feedback;

import java.time.LocalDateTime;

public record FeedbackResponse(

        Long id,
        Long userId,
        Long productId,
        String productName,
        FeedbackType feedbackType,
        LocalDateTime createdAt,
        LocalDateTime updatedAt

) {
}
