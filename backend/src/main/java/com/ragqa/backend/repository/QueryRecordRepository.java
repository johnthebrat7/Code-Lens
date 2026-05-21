// backend/src/main/java/com/ragqa/backend/repository/QueryRecordRepository.java
package com.ragqa.backend.repository;

import com.ragqa.backend.entity.QueryRecord;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;

public interface QueryRecordRepository extends JpaRepository<QueryRecord, Long> {
    Page<QueryRecord> findByRepoIdOrderByCreatedAtDesc(String repoId, Pageable pageable);
    Page<QueryRecord> findAllByOrderByCreatedAtDesc(Pageable pageable);
}