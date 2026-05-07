package com.entity.vo;

import lombok.Data;
import java.util.List;

@Data
public class BatchEditTask {
    private Long id;
    private String name;
    private String taskType;
    private String model;
    private Integer status;
    private String date;
    private Integer count;
    private List<BaseRecord> details;
}
