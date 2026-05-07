package com.utils;

import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Component;

@Component
public class PasswordUtil {
    private final BCryptPasswordEncoder encoder = new BCryptPasswordEncoder(12);

    public String hash(String plain) {
        return encoder.encode(plain);
    }

    public boolean verify(String plain, String hashed) {
        return encoder.matches(plain, hashed);
    }
}
