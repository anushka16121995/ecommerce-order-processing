
package com.example.ecommerce.feedback;

import com.example.ecommerce.exception.ResourceNotFoundException;
import com.example.ecommerce.product.Product;
import com.example.ecommerce.product.ProductRepository;
import com.example.ecommerce.user.UserRepository;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class ProductFeedbackService {

    private final ProductFeedbackRepository feedbackRepository;
    private final ProductRepository productRepository;
    private final UserRepository userRepository;

    public ProductFeedbackService(
            ProductFeedbackRepository feedbackRepository,
            ProductRepository productRepository,
            UserRepository userRepository
    ) {
        this.feedbackRepository = feedbackRepository;
        this.productRepository = productRepository;
        this.userRepository = userRepository;
    }


    @Transactional
    public FeedbackResponse saveFeedback(
            FeedbackRequest request
    ) {

        validateUser(request.userId());

        Product product = productRepository
                .findById(request.productId())
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Product not found: "
                                        + request.productId()
                        )
                );

        feedbackRepository.upsertFeedback(
                request.userId(),
                request.productId(),
                request.feedbackType().name()
        );

        ProductFeedback savedFeedback =
                feedbackRepository
                        .findByUserIdAndProductId(
                                request.userId(),
                                request.productId()
                        )
                        .orElseThrow();

        return mapToResponse(
                savedFeedback,
                product.getName()
        );
    }


    @Transactional(readOnly = true)
    public List<FeedbackResponse> getUserFeedback(
            Long userId
    ) {

        validateUser(userId);

        List<ProductFeedback> feedback =
                feedbackRepository
                        .findByUserIdOrderByUpdatedAtDesc(
                                userId
                        );

        List<Long> productIds = feedback.stream()
                .map(ProductFeedback::getProductId)
                .distinct()
                .toList();

        Map<Long, String> productNames = new HashMap<>();

        for (Product product :
                productRepository.findAllById(productIds)) {

            productNames.put(
                    product.getId(),
                    product.getName()
            );
        }

        return feedback.stream()
                .map(item -> mapToResponse(
                        item,
                        productNames.getOrDefault(
                                item.getProductId(),
                                "Unavailable product"
                        )
                ))
                .toList();
    }


    @Transactional(readOnly = true)
    public Map<String, Object> getUserProfile(
            Long userId
    ) {

        validateUser(userId);

        long likes =
                feedbackRepository
                        .countByUserIdAndFeedbackType(
                                userId,
                                FeedbackType.LIKE
                        );

        long dislikes =
                feedbackRepository
                        .countByUserIdAndFeedbackType(
                                userId,
                                FeedbackType.DISLIKE
                        );

        Map<String, Object> profile = new HashMap<>();

        profile.put("userId", userId);
        profile.put("likedProducts", likes);
        profile.put("dislikedProducts", dislikes);
        profile.put("totalFeedback", likes + dislikes);

        return profile;
    }


    @Transactional
    public void deleteFeedback(
            Long userId,
            Long productId
    ) {

        validateUser(userId);

        feedbackRepository.deleteByUserIdAndProductId(
                userId,
                productId
        );
    }


    private void validateUser(Long userId) {

        if (!userRepository.existsById(userId)) {

            throw new ResourceNotFoundException(
                    "User not found: " + userId
            );
        }
    }


    private FeedbackResponse mapToResponse(
            ProductFeedback feedback,
            String productName
    ) {

        return new FeedbackResponse(
                feedback.getId(),
                feedback.getUserId(),
                feedback.getProductId(),
                productName,
                feedback.getFeedbackType(),
                feedback.getCreatedAt(),
                feedback.getUpdatedAt()
        );
    }
}
