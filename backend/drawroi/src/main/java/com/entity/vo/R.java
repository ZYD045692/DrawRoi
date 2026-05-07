package com.entity.vo;

import lombok.Data;
import java.time.Instant;

@Data
public class R<T> {
    private int code;
    private String message;
    private T data;
    private long timestamp;

    public R() {
        this.timestamp = Instant.now().toEpochMilli();
    }

    public static <T> R<T> ok(T data) {
        R<T> r = new R<>();
        r.setCode(200);
        r.setMessage("success");
        r.setData(data);
        return r;
    }

    public static <T> R<T> ok() {
        return ok(null);
    }

    public static <T> R<T> created(T data) {
        R<T> r = new R<>();
        r.setCode(201);
        r.setMessage("success");
        r.setData(data);
        return r;
    }

    public static <T> R<T> error(int code, String message) {
        R<T> r = new R<>();
        r.setCode(code);
        r.setMessage(message);
        return r;
    }
}
