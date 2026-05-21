package com.ragqa.backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record SourceReferenceDto(
    @JsonProperty("file_path") String filePath,
    @JsonProperty("start_line") Integer startLine,
    @JsonProperty("end_line") Integer endLine,
    @JsonProperty("relevance_score") Double relevanceScore,
    String snippet
) {}