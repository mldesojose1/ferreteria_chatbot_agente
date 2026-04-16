package com.ferreteria.chatbot.dto;
import com.fasterxml.jackson.databind.JsonNode;
public record AgentResponse(String reply, JsonNode proforma) {}
