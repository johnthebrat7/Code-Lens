package com.ragqa.backend.dto;

import java.util.List;

public record QueryResponseDto(String answer, List<SourceReferenceDto> sources) {}