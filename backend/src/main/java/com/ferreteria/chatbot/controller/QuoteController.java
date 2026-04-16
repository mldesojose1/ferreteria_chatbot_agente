package com.ferreteria.chatbot.controller;

import com.fasterxml.jackson.databind.JsonNode;
import com.ferreteria.chatbot.model.Quote;
import com.ferreteria.chatbot.repository.QuoteRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.UUID;

@RestController
@RequestMapping("/api/v1/quotes")
@RequiredArgsConstructor
public class QuoteController {

    private final QuoteRepository quoteRepository;

    @PostMapping("/generate")
    public ResponseEntity<?> generateQuote(@RequestBody JsonNode proformaData) {
        // En la implementación real se mapearía el JSON a entidades Quote/QuoteItem
        return ResponseEntity.ok().build();
    }

    @GetMapping("/{quoteId}")
    public ResponseEntity<Quote> getQuote(@PathVariable UUID quoteId) {
        return quoteRepository.findById(quoteId)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }
}
