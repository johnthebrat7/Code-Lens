package com.ragqa.backend.client;

import com.ragqa.backend.dto.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.reactive.function.client.WebClientResponseException;

@Component
public class InferenceServiceClient {

    private static final Logger log = LoggerFactory.getLogger(InferenceServiceClient.class);

    private final WebClient webClient;

    public InferenceServiceClient(WebClient inferenceWebClient) {
        this.webClient = inferenceWebClient;
    }

    public HealthResponseDto health() {
        return webClient.get()
            .uri("/health")
            .retrieve()
            .bodyToMono(HealthResponseDto.class)
            .block();
    }

    public IngestResponseDto ingest(IngestRequestDto request) {
        log.info("Forwarding /ingest to Python service: repoUrl={} branch={}",
            request.repoUrl(), request.branch());
        try {
            return webClient.post()
                .uri("/ingest")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(request)
                .retrieve()
                .bodyToMono(IngestResponseDto.class)
                .block();
        } catch (WebClientResponseException e) {
            log.error("Python /ingest returned {}: {}", e.getStatusCode(), e.getResponseBodyAsString());
            throw e;
        }
    }

    public QueryResponseDto query(QueryRequestDto request) {
        log.info("Forwarding /query to Python service: repoId={} topK={}",
            request.repoId(), request.topK());
        try {
            return webClient.post()
                .uri("/query")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(request)
                .retrieve()
                .bodyToMono(QueryResponseDto.class)
                .block();
        } catch (WebClientResponseException e) {
            log.error("Python /query returned {}: {}", e.getStatusCode(), e.getResponseBodyAsString());
            throw e;
        }
    }
}