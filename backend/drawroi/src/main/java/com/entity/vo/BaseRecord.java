package com.entity.vo;

import lombok.Data;

@Data
public class BaseRecord {
    private Long id;
    private String name;
    private String date;
    private String image1;
    private String image2;
    private String result;
    private String resultHeatmap;
    private Integer status;
}
