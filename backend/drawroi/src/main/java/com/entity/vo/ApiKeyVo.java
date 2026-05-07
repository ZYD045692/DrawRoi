package com.entity.vo;

import lombok.Data;

@Data
public class ApiKeyVo {
    private Long id;
    private String name;
    private String keyValue;
    private String createdAt;
    private String expiresAt;
    private String lastUsedAt;
    private Integer status;
}
