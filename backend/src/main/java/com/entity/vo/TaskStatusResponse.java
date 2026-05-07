package com.entity.vo;

import lombok.Data;

@Data
public class TaskStatusResponse {
    private Long id;
    private Integer status;
    private Integer processedCount;
    private Integer totalCount;
    private Integer progress;
}
