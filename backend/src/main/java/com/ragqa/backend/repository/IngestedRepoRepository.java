// backend/src/main/java/com/ragqa/backend/repository/IngestedRepoRepository.java
package com.ragqa.backend.repository;

import com.ragqa.backend.entity.IngestedRepo;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.Optional;

public interface IngestedRepoRepository extends JpaRepository<IngestedRepo, Long> {
    Optional<IngestedRepo> findByRepoId(String repoId);
    boolean existsByRepoId(String repoId);
}