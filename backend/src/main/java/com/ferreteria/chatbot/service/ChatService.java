package com.ferreteria.chatbot.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.ferreteria.chatbot.dto.*;
import com.ferreteria.chatbot.model.ChatMessage;
import com.ferreteria.chatbot.model.ChatSession;
import com.ferreteria.chatbot.repository.ChatMessageRepository;
import com.ferreteria.chatbot.repository.ChatSessionRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class ChatService {

    private final ChatSessionRepository chatSessionRepository;
    private final ChatMessageRepository chatMessageRepository;
    private final AgentService agentService;

    @Transactional
    public SessionResponse createSession(SessionCreateRequest request) {
        ChatSession session = ChatSession.builder()
                .clientName(request.clientName())
                .channel(request.channel() != null ? request.channel() : "web")
                .build();
        chatSessionRepository.save(session);
        return new SessionResponse(session.getId(), session.getCreatedAt());
    }

    @Transactional
    public ChatMessageResponse sendMessage(ChatMessageRequest request) {
        ChatSession session = chatSessionRepository.findById(request.sessionId())
                .orElseThrow(() -> new RuntimeException("Session not found"));

        ChatMessage userMessage = ChatMessage.builder()
                .session(session)
                .role("user")
                .content(request.message())
                .build();
        chatMessageRepository.save(userMessage);

        List<MessageHistoryDto> history = chatMessageRepository
                .findTop10BySessionIdOrderByCreatedAtDesc(session.getId())
                .stream()
                .map(m -> new MessageHistoryDto(m.getRole(), m.getContent()))
                .toList();

        AgentRequest agentRequest = new AgentRequest(session.getId(), request.message(), history);
        AgentResponse agentResponse = agentService.sendToAgent(agentRequest);

        ChatMessage assistantMessage = ChatMessage.builder()
                .session(session)
                .role("assistant")
                .content(agentResponse.reply())
                .build();
        chatMessageRepository.save(assistantMessage);

        JsonNode proforma = agentResponse.proforma();
        boolean hasQuote = proforma != null && !proforma.isNull() && !proforma.isEmpty();

        return new ChatMessageResponse(assistantMessage.getId(), agentResponse.reply(), hasQuote, proforma);
    }
}
