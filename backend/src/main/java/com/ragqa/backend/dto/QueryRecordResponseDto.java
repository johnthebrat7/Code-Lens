package com.ragqa.backend.dto;

import java.time.Instant;
import java.util.List;

public record QueryRecordResponseDto(
    Long id,
    String repoId,
    String question,
    String answer,
    List<SourceReferenceDto> sources,
    Integer topK,
    Long latencyMs,
    Instant createdAt
) {}