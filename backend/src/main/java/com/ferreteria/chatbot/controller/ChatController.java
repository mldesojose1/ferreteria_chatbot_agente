package com.ferreteria.chatbot.controller;

import com.ferreteria.chatbot.dto.ChatMessageRequest;
import com.ferreteria.chatbot.dto.ChatMessageResponse;
import com.ferreteria.chatbot.dto.SessionCreateRequest;
import com.ferreteria.chatbot.dto.SessionResponse;
import com.ferreteria.chatbot.service.ChatService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/chat")
@RequiredArgsConstructor
public class ChatController {

    private final ChatService chatService;

    @PostMapping("/session")
    public ResponseEntity<SessionResponse> createSession(@Valid @RequestBody SessionCreateRequest request) {
        return ResponseEntity.ok(chatService.createSession(request));
    }

    @PostMapping("/message")
    public ResponseEntity<ChatMessageResponse> sendMessage(@Valid @RequestBody ChatMessageRequest request) {
        return ResponseEntity.ok(chatService.sendMessage(request));
    }
}
