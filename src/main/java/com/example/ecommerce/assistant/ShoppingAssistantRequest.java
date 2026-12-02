
package com.example.ecommerce.assistant;

import jakarta.validation.constraints.*;
import java.math.BigDecimal;

public record ShoppingAssistantRequest(

        @NotBlank(message = "Please describe what you are looking for")
        @Size(max = 1000)
        String query,

        @DecimalMin(value = "0.0")
        BigDecimal maxBudget,

        @Min(1)
        @Max(20)
        Integer limit

) {
}
