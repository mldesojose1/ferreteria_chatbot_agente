package com.ferreteria.chatbot.dto;
import jakarta.validation.constraints.NotBlank;
public record SessionCreateRequest(
    @NotBlank(message = "clientName is required") String clientName, 
    String channel
) {}
