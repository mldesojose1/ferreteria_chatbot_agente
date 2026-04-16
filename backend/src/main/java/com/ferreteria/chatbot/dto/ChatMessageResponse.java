package com.ferreteria.chatbot.dto;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.UUID;
public record ChatMessageResponse(
    UUID messageId, 
    String response, 
    Boolean hasQuote, 
    JsonNode proforma
) {}
