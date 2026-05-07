package com.entity;

import jakarta.persistence.*;
import lombok.Data;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;

@Data
@Entity
@Table(name = "task")
public class Task {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "user_id", nullable = false)
    private Long userId;

    @Column(name = "model_id", nullable = false)
    private Long modelId;

    @Column(nullable = false, length = 255)
    private String name;

    @Column(name = "task_type", nullable = false, length = 20)
    private String taskType;

    @Column(name = "total_count", nullable = false)
    private Integer totalCount = 1;

    @Column(name = "processed_count", nullable = false)
    private Integer processedCount = 0;

    @Column(nullable = false)
    private Integer status = 0;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @Column(name = "completed_at")
    private LocalDateTime completedAt;
}
