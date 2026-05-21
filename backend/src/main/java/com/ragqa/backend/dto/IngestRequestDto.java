package com.ragqa.backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.NotBlank;

public record IngestRequestDto(
    @JsonProperty("repo_url") @NotBlank String repoUrl,
    String branch
) {}