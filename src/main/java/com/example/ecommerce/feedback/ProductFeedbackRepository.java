
package com.example.ecommerce.feedback;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface ProductFeedbackRepository
        extends JpaRepository<ProductFeedback, Long> {

    Optional<ProductFeedback> findByUserIdAndProductId(
            Long userId,
            Long productId
    );

    List<ProductFeedback> findByUserIdOrderByUpdatedAtDesc(
            Long userId
    );

    List<ProductFeedback> findByUserIdAndFeedbackType(
            Long userId,
            FeedbackType feedbackType
    );

    long countByUserIdAndFeedbackType(
            Long userId,
            FeedbackType feedbackType
    );

    void deleteByUserIdAndProductId(
            Long userId,
            Long productId
    );

    @Modifying(clearAutomatically = true)
    @Query(value = """
            INSERT INTO product_feedback
                (user_id, product_id, feedback_type,
                 created_at, updated_at)
            VALUES
                (:userId, :productId, :feedbackType,
                 CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            ON DUPLICATE KEY UPDATE
                feedback_type = :feedbackType,
                updated_at = CURRENT_TIMESTAMP
            """, nativeQuery = true)
    void upsertFeedback(
            @Param("userId") Long userId,
            @Param("productId") Long productId,
            @Param("feedbackType") String feedbackType
    );
}
