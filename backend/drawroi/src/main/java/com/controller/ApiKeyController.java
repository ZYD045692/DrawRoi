package com.controller;

import com.annotation.CurrentUser;
import com.exception.BusinessException;
import com.entity.vo.ApiKeyVo;
import com.entity.vo.R;
import com.service.ApiKeyService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.Data;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Mono;

import java.util.List;

@RestController
@RequestMapping("/api-keys")
@Tag(name = "API Key 管理", description = "创建、查询、删除 API Key")
@RequiredArgsConstructor
public class ApiKeyController {

    private final ApiKeyService apiKeyService;

    @PostMapping
    @Operation(summary = "创建 API Key")
    public Mono<R<ApiKeyVo>> createApiKey(@CurrentUser Long userId, @RequestBody CreateRequest req) {
        if (req.getName() == null || req.getName().trim().isEmpty()) {
            return Mono.error(new BusinessException(400, "Key 名称不能为空"));
        }
        return apiKeyService.createApiKey(userId, req.getName().trim()).map(R::created);
    }

    @GetMapping
    @Operation(summary = "查询用户的 API Key 列表")
    public Mono<R<List<ApiKeyVo>>> listApiKeys(@CurrentUser Long userId) {
        return apiKeyService.listApiKeys(userId).map(R::ok);
    }

    @DeleteMapping("/{id}")
    @Operation(summary = "删除 API Key")
    public Mono<R<Void>> deleteApiKey(@CurrentUser Long userId, @PathVariable Long id) {
        return apiKeyService.deleteApiKey(userId, id).then(Mono.just(R.ok()));
    }

    @Data
    public static class CreateRequest {
        private String name;
    }
}
