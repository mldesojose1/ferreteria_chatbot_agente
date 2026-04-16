package com.ferreteria.chatbot.service;

import com.ferreteria.chatbot.dto.AgentRequest;
import com.ferreteria.chatbot.dto.AgentResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

@Service
@RequiredArgsConstructor
public class AgentService {

    private final RestTemplate restTemplate;

    @Value("${agent.base-url}")
    private String agentBaseUrl;

    public AgentResponse sendToAgent(AgentRequest request) {
        return restTemplate.postForObject(
            agentBaseUrl + "/agent/chat",
            request,
            AgentResponse.class
        );
    }
}
