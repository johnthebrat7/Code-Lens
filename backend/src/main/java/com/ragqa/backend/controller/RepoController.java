package com.ragqa.backend.controller;

import com.ragqa.backend.dto.IngestRequestDto;
import com.ragqa.backend.entity.IngestedRepo;
import com.ragqa.backend.service.RepoService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/repos")
public class RepoController {

    private final RepoService repoService;

    public RepoController(RepoService repoService) {
        this.repoService = repoService;
    }

    @PostMapping
    public IngestedRepo ingest(@Valid @RequestBody IngestRequestDto request) {
        return repoService.ingest(request);
    }

    @GetMapping
    public List<IngestedRepo> listAll() {
        return repoService.listAll();
    }

    @GetMapping("/{id}")
    public ResponseEntity<IngestedRepo> getById(@PathVariable Long id) {
        return repoService.findById(id)
            .map(ResponseEntity::ok)
            .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/by-repo-id/{repoId}")
    public ResponseEntity<IngestedRepo> getByRepoId(@PathVariable String repoId) {
        return repoService.findByRepoId(repoId)
            .map(ResponseEntity::ok)
            .orElse(ResponseEntity.notFound().build());
    }
}