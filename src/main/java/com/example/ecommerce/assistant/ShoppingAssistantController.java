
package com.example.ecommerce.assistant;

import jakarta.validation.Valid;

import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/assistant")
public class ShoppingAssistantController {

    private final ShoppingAssistantService assistantService;

    public ShoppingAssistantController(
            ShoppingAssistantService assistantService
    ) {
        this.assistantService = assistantService;
    }

    @PostMapping("/search")
    public List<ShoppingAssistantResponse> search(
            @Valid @RequestBody ShoppingAssistantRequest request
    ) {
        return assistantService.search(request);
    }
}
