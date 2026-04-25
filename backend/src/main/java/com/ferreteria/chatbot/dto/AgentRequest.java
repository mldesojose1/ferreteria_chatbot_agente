package com.ferreteria.chatbot.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;
import java.util.UUID;

public record AgentRequest(
    @JsonProperty("session_id") UUID sessionId,
    @JsonProperty("message") String message,
    @JsonProperty("history") List<MessageHistoryDto> history
) {}
