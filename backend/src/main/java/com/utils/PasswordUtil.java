package com.utils;

import org.springframework.stereotype.Component;

@Component
public class PasswordUtil {

    public boolean verify(String rawHash, String storedHash) {
        return rawHash.equals(storedHash);
    }
}