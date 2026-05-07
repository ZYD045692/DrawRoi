package com.service;

import com.dao.ApiKeyRepository;
import com.entity.ApiKey;
import com.entity.vo.ApiKeyVo;
import com.exception.BusinessException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class ApiKeyService {

    private final ApiKeyRepository apiKeyRepository;

    public Mono<ApiKeyVo> createApiKey(Long userId, String name) {
        return Mono.fromCallable(() -> {
            ApiKey key = new ApiKey();
            key.setUserId(userId);
            key.setName(name);
            key.setKeyValue("sk-drawroi-" + UUID.randomUUID().toString().replace("-", "").substring(0, 32));
            key.setStatus(1);
            return apiKeyRepository.save(key);
        }).subscribeOn(Schedulers.boundedElastic()).map(this::toVo);
    }

    public Mono<List<ApiKeyVo>> listApiKeys(Long userId) {
        return Mono.fromCallable(() -> apiKeyRepository.findByUserId(userId))
                .subscribeOn(Schedulers.boundedElastic())
                .map(list -> list.stream().map(key -> {
                    ApiKeyVo vo = toVo(key);
                    vo.setKeyValue(maskKey(key.getKeyValue()));
                    return vo;
                }).collect(Collectors.toList()));
    }

    public Mono<Void> deleteApiKey(Long userId, Long id) {
        return Mono.fromCallable(() -> {
            ApiKey key = apiKeyRepository.findById(id).orElse(null);
            if (key == null || !key.getUserId().equals(userId)) {
                throw new BusinessException(404, "API Key 不存在");
            }
            apiKeyRepository.delete(key);
            return null;
        }).subscribeOn(Schedulers.boundedElastic()).then();
    }

    public Mono<ApiKey> validateApiKey(String keyValue) {
        return Mono.fromCallable(() -> apiKeyRepository.findByKeyValue(keyValue).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(key -> {
                    if (key == null) return Mono.error(new BusinessException(401, "Invalid API key"));
                    if (key.getStatus() != 1) return Mono.error(new BusinessException(401, "API key disabled"));
                    if (key.getExpiresAt() != null && key.getExpiresAt().isBefore(LocalDateTime.now())) {
                        return Mono.error(new BusinessException(401, "API key expired"));
                    }
                    key.setLastUsedAt(LocalDateTime.now());
                    apiKeyRepository.save(key);
                    return Mono.just(key);
                });
    }

    private String maskKey(String key) {
        if (key == null || key.length() <= 12) return key;
        return key.substring(0, 8) + "****" + key.substring(key.length() - 4);
    }

    private ApiKeyVo toVo(ApiKey key) {
        ApiKeyVo vo = new ApiKeyVo();
        vo.setId(key.getId());
        vo.setName(key.getName());
        vo.setKeyValue(key.getKeyValue());
        vo.setCreatedAt(key.getCreatedAt() != null ? key.getCreatedAt().toString() : null);
        vo.setExpiresAt(key.getExpiresAt() != null ? key.getExpiresAt().toString() : null);
        vo.setLastUsedAt(key.getLastUsedAt() != null ? key.getLastUsedAt().toString() : null);
        vo.setStatus(key.getStatus());
        return vo;
    }
}
