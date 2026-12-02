
package com.example.ecommerce.adaptive;

import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/adaptive")
public class AdaptiveRecommendationController {

    private final AdaptiveRecommendationService
            adaptiveRecommendationService;

    public AdaptiveRecommendationController(
            AdaptiveRecommendationService
                    adaptiveRecommendationService
    ) {

        this.adaptiveRecommendationService =
                adaptiveRecommendationService;
    }


    @GetMapping("/users/{userId}")
    public List<AdaptiveRecommendationResponse>
    getRecommendations(

            @PathVariable Long userId,

            @RequestParam(defaultValue = "8")
            int limit
    ) {

        int safeLimit =
                Math.max(1, Math.min(limit, 20));

        return adaptiveRecommendationService
                .getRecommendations(
                        userId,
                        safeLimit
                );
    }


    @GetMapping("/users/{userId}/profile")
    public CustomerPreferenceProfile getProfile(

            @PathVariable Long userId
    ) {

        return adaptiveRecommendationService
                .getProfile(userId);
    }
}
