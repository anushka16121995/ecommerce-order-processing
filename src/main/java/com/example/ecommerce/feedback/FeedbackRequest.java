
package com.example.ecommerce.feedback;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

public record FeedbackRequest(

        @NotNull
        @Positive
        Long userId,

        @NotNull
        @Positive
        Long productId,

        @NotNull
        FeedbackType feedbackType

) {
}
