package com.ragqa.backend.service;

import com.ragqa.backend.client.InferenceServiceClient;
import com.ragqa.backend.dto.IngestRequestDto;
import com.ragqa.backend.dto.IngestResponseDto;
import com.ragqa.backend.entity.IngestedRepo;
import com.ragqa.backend.repository.IngestedRepoRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Optional;

@Service
public class RepoService {

    private final InferenceServiceClient inferenceClient;
    private final IngestedRepoRepository repoRepository;

    public RepoService(InferenceServiceClient inferenceClient, IngestedRepoRepository repoRepository) {
        this.inferenceClient = inferenceClient;
        this.repoRepository = repoRepository;
    }

    @Transactional
    public IngestedRepo ingest(IngestRequestDto request) {
        String branch = (request.branch() == null || request.branch().isBlank()) ? "main" : request.branch();
        IngestRequestDto normalized = new IngestRequestDto(request.repoUrl(), branch);

        // Forward to Python. This does the heavy lifting (clone, parse, embed).
        IngestResponseDto pythonResponse = inferenceClient.ingest(normalized);

        // Upsert: re-ingesting the same repo updates the existing row.
        IngestedRepo entity = repoRepository.findByRepoId(pythonResponse.repoId())
            .orElseGet(IngestedRepo::new);

        entity.setRepoUrl(normalized.repoUrl());
        entity.setRepoId(pythonResponse.repoId());
        entity.setBranch(branch);
        entity.setFilesProcessed(pythonResponse.filesProcessed());
        entity.setChunksCreated(pythonResponse.chunksCreated());
        entity.setStatus(pythonResponse.status());

        return repoRepository.save(entity);
    }

    public List<IngestedRepo> listAll() {
        return repoRepository.findAll();
    }

    public Optional<IngestedRepo> findById(Long id) {
        return repoRepository.findById(id);
    }

    public Optional<IngestedRepo> findByRepoId(String repoId) {
        return repoRepository.findByRepoId(repoId);
    }
}