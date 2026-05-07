package com.entity.vo;

import lombok.Data;

@Data
public class EditModel {
    private Long id;
    private String name;
    private String description;
    private Integer status;
    private Integer batchSize;
    private String endpointUrl;
    private String createdAt;
    private String updatedAt;
}
