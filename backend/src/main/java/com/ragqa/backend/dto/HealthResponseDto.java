package com.ragqa.backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record HealthResponseDto(
    String status,
    @JsonProperty("llm_connected") Boolean llmConnected
) {}