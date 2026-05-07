package com.entity;

import jakarta.persistence.*;
import lombok.Data;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;

@Data
@Entity
@Table(name = "task_detail")
public class TaskDetail {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "task_id", nullable = false)
    private Long taskId;

    @Column(nullable = false, length = 255)
    private String name;

    @Column(name = "opt_image_url", nullable = false, length = 500)
    private String optImageUrl;

    @Column(name = "sar_image_url", nullable = false, length = 500)
    private String sarImageUrl;

    @Column(name = "result_url", length = 500)
    private String resultUrl;

    @Column(name = "result_heatmap_url", length = 500)
    private String resultHeatmapUrl;

    @Column(nullable = false)
    private Integer status = 0;

    @Column(name = "error_message", length = 1000)
    private String errorMessage;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @Column(name = "completed_at")
    private LocalDateTime completedAt;
}
