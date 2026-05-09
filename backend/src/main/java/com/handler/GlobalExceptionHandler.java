package com.handler;

import com.entity.vo.R;
import com.exception.BusinessException;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.ExceptionHandler;

import org.springframework.web.server.ServerWebInputException;
import reactor.core.publisher.Mono;

@Slf4j
@ControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(BusinessException.class)
    public Mono<ResponseEntity<R<?>>> handleBusinessException(BusinessException e) {
        int code = e.getCode();
        HttpStatus status = code == 401 ? HttpStatus.UNAUTHORIZED
                : code == 403 ? HttpStatus.FORBIDDEN
                : code == 404 ? HttpStatus.NOT_FOUND
                : HttpStatus.BAD_REQUEST;
        return Mono.just(ResponseEntity.status(status)
                .body(R.error(code, e.getMessage())));
    }

    @ExceptionHandler(ServerWebInputException.class)
    public Mono<ResponseEntity<R<?>>> handleValidationException(ServerWebInputException e) {
        return Mono.just(ResponseEntity.status(HttpStatus.BAD_REQUEST)
                .body(R.error(400, "请求参数错误: " + e.getMessage())));
    }

    @ExceptionHandler(Exception.class)
    public Mono<ResponseEntity<R<?>>> handleException(Exception e) {
        log.error("服务器内部错误", e);
        return Mono.just(ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(R.error(500, "服务器内部错误: " + e.getMessage())));
    }
}
