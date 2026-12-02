
package com.example.ecommerce.feedback;

import jakarta.validation.Valid;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/feedback")
public class ProductFeedbackController {

    private final ProductFeedbackService feedbackService;

    public ProductFeedbackController(
            ProductFeedbackService feedbackService
    ) {
        this.feedbackService = feedbackService;
    }


    @PostMapping
    public FeedbackResponse saveFeedback(
            @Valid @RequestBody FeedbackRequest request
    ) {

        return feedbackService.saveFeedback(request);
    }


    @GetMapping("/users/{userId}")
    public List<FeedbackResponse> getUserFeedback(
            @PathVariable Long userId
    ) {

        return feedbackService.getUserFeedback(userId);
    }


    @GetMapping("/users/{userId}/profile")
    public Map<String, Object> getUserProfile(
            @PathVariable Long userId
    ) {

        return feedbackService.getUserProfile(userId);
    }


    @DeleteMapping("/users/{userId}/products/{productId}")
    public ResponseEntity<Void> deleteFeedback(
            @PathVariable Long userId,
            @PathVariable Long productId
    ) {

        feedbackService.deleteFeedback(
                userId,
                productId
        );

        return ResponseEntity.noContent().build();
    }
}
