package com.entity.vo;

import lombok.Data;

@Data
public class EditTask {
    private Long id;
    private String name;
    private String taskType;
    private String model;
    private Integer status;
    private String date;
    private String image1;
    private String image2;
    private String result;
    private String resultHeatmap;
}
