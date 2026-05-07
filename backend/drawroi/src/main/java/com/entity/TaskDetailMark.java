package com.entity;

import jakarta.persistence.*;
import lombok.Data;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;

@Data
@Entity
@Table(name = "task_detail_mark")
public class TaskDetailMark {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "task_detail_id", nullable = false)
    private Long taskDetailId;

    @Column(name = "task_id", nullable = false)
    private Long taskId;

    @Column(name = "marked_by", nullable = false)
    private Long markedBy;

    @Column(length = 500)
    private String remark;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;
}
