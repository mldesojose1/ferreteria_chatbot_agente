package com.ferreteria.chatbot.dto;
import java.util.List;
import java.util.UUID;
public record AgentRequest(UUID sessionId, String message, List<MessageHistoryDto> history) {}
