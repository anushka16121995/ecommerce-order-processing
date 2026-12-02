
package com.example.ecommerce.adaptive;

import java.util.List;
import java.util.Map;

public record CustomerPreferenceProfile(

        Long userId,

        int purchasedProducts,

        int likedProducts,

        int dislikedProducts,

        List<String> favoriteClusters,

        Map<String, Double> clusterPreferences

) {
}
