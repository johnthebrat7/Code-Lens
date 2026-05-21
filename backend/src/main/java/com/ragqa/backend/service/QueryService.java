package com.ragqa.backend.service;

import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;
import com.ragqa.backend.client.InferenceServiceClient;
import com.ragqa.backend.dto.QueryRecordResponseDto;
import com.ragqa.backend.dto.QueryRequestDto;
import com.ragqa.backend.dto.QueryResponseDto;
import com.ragqa.backend.dto.SourceReferenceDto;
import com.ragqa.backend.entity.QueryRecord;
import com.ragqa.backend.repository.QueryRecordRepository;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
public class QueryService {

    private final InferenceServiceClient inferenceClient;
    private final QueryRecordRepository queryRepository;
    private final ObjectMapper objectMapper;

    public QueryService(InferenceServiceClient inferenceClient,
                        QueryRecordRepository queryRepository,
                        ObjectMapper objectMapper) {
        this.inferenceClient = inferenceClient;
        this.queryRepository = queryRepository;
        this.objectMapper = objectMapper;
    }

    @Transactional
    public QueryRecordResponseDto ask(QueryRequestDto request) {
        Integer topK = (request.topK() == null || request.topK() <= 0) ? 6 : request.topK();
        QueryRequestDto normalized = new QueryRequestDto(request.repoId(), request.question(), topK);

        long started = System.currentTimeMillis();
        QueryResponseDto pythonResponse = inferenceClient.query(normalized);
        long latency = System.currentTimeMillis() - started;

        QueryRecord record = new QueryRecord();
        record.setRepoId(normalized.repoId());
        record.setQuestion(normalized.question());
        record.setAnswer(pythonResponse.answer());
        record.setTopK(topK);
        record.setLatencyMs(latency);

        try {
            record.setSourcesJson(objectMapper.writeValueAsString(pythonResponse.sources()));
        } catch (Exception e) {
            throw new RuntimeException("Failed to serialize sources for persistence", e);
        }

        QueryRecord saved = queryRepository.save(record);

        return new QueryRecordResponseDto(
            saved.getId(), saved.getRepoId(), saved.getQuestion(), saved.getAnswer(),
            pythonResponse.sources(), saved.getTopK(), saved.getLatencyMs(), saved.getCreatedAt()
        );
    }

    public Page<QueryRecordResponseDto> history(Pageable pageable) {
        return queryRepository.findAllByOrderByCreatedAtDesc(pageable).map(this::toDto);
    }

    public Page<QueryRecordResponseDto> historyByRepo(String repoId, Pageable pageable) {
        return queryRepository.findByRepoIdOrderByCreatedAtDesc(repoId, pageable).map(this::toDto);
    }

    private QueryRecordResponseDto toDto(QueryRecord record) {
        List<SourceReferenceDto> sources;
        try {
            sources = objectMapper.readValue(
                record.getSourcesJson(),
                new TypeReference<List<SourceReferenceDto>>() {}
            );
        } catch (Exception e) {
            sources = List.of();
        }
        return new QueryRecordResponseDto(
            record.getId(), record.getRepoId(), record.getQuestion(), record.getAnswer(),
            sources, record.getTopK(), record.getLatencyMs(), record.getCreatedAt()
        );
    }
}