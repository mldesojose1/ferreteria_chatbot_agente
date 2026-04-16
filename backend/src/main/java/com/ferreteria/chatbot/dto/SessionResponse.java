package com.ferreteria.chatbot.dto;
import java.time.LocalDateTime;
import java.util.UUID;
public record SessionResponse(UUID sessionId, LocalDateTime createdAt) {}
