package com.ragqa.backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record IngestResponseDto(
    @JsonProperty("repo_id") String repoId,
    @JsonProperty("files_processed") Integer filesProcessed,
    @JsonProperty("chunks_created") Integer chunksCreated,
    String status
) {}