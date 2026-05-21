package com.ragqa.backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.NotBlank;

public record QueryRequestDto(
    @JsonProperty("repo_id") @NotBlank String repoId,
    @NotBlank String question,
    @JsonProperty("top_k") Integer topK
) {}