package com.entity.vo;

import lombok.Data;

@Data
public class AuthResponse {
    private String id;
    private String name;
    private String firstName;
    private String lastName;
    private String email;
    private String avatar;
    private String token;
    private String refreshToken;
}
