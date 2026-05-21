// backend/src/main/java/com/ragqa/backend/entity/IngestedRepo.java
package com.ragqa.backend.entity;

import jakarta.persistence.*;
import java.time.Instant;

@Entity
@Table(
    name = "ingested_repo",
    uniqueConstraints = @UniqueConstraint(name = "uk_repo_id", columnNames = "repo_id")
)
public class IngestedRepo {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "repo_url", nullable = false, length = 1024)
    private String repoUrl;

    @Column(name = "repo_id", nullable = false, length = 256)
    private String repoId;

    @Column(name = "branch", length = 256)
    private String branch;

    @Column(name = "files_processed")
    private Integer filesProcessed;

    @Column(name = "chunks_created")
    private Integer chunksCreated;

    @Column(name = "status", length = 64)
    private String status;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @PrePersist
    void onCreate() {
        Instant now = Instant.now();
        this.createdAt = now;
        this.updatedAt = now;
    }

    @PreUpdate
    void onUpdate() {
        this.updatedAt = Instant.now();
    }

    // --- getters / setters ---
    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }

    public String getRepoUrl() { return repoUrl; }
    public void setRepoUrl(String repoUrl) { this.repoUrl = repoUrl; }

    public String getRepoId() { return repoId; }
    public void setRepoId(String repoId) { this.repoId = repoId; }

    public String getBranch() { return branch; }
    public void setBranch(String branch) { this.branch = branch; }

    public Integer getFilesProcessed() { return filesProcessed; }
    public void setFilesProcessed(Integer filesProcessed) { this.filesProcessed = filesProcessed; }

    public Integer getChunksCreated() { return chunksCreated; }
    public void setChunksCreated(Integer chunksCreated) { this.chunksCreated = chunksCreated; }

    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }

    public Instant getCreatedAt() { return createdAt; }
    public Instant getUpdatedAt() { return updatedAt; }
}