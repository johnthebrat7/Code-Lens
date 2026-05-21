package com.ragqa.backend.controller;

import com.ragqa.backend.dto.QueryRecordResponseDto;
import com.ragqa.backend.dto.QueryRequestDto;
import com.ragqa.backend.service.QueryService;
import jakarta.validation.Valid;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
public class QueryController {

    private final QueryService queryService;

    public QueryController(QueryService queryService) {
        this.queryService = queryService;
    }

    @PostMapping("/query")
    public QueryRecordResponseDto query(@Valid @RequestBody QueryRequestDto request) {
        return queryService.ask(request);
    }

    @GetMapping("/queries")
    public Page<QueryRecordResponseDto> history(
        @PageableDefault(size = 20, sort = "createdAt", direction = Sort.Direction.DESC) Pageable pageable
    ) {
        return queryService.history(pageable);
    }

    @GetMapping("/queries/by-repo/{repoId}")
    public Page<QueryRecordResponseDto> historyByRepo(
        @PathVariable String repoId,
        @PageableDefault(size = 20, sort = "createdAt", direction = Sort.Direction.DESC) Pageable pageable
    ) {
        return queryService.historyByRepo(repoId, pageable);
    }
}