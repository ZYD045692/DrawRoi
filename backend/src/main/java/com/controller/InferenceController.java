package com.controller;

import com.annotation.CurrentUser;
import com.entity.vo.*;
import com.service.TaskService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.http.codec.multipart.FilePart;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Mono;

@RestController
@Tag(name = "统一推理入口", description = "POST /{modelName} 自动识别单图/批量")
@RequiredArgsConstructor
public class InferenceController {

    private final TaskService taskService;

    @PostMapping(value = "/{modelName}", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @Operation(summary = "按模型名创建检测任务，自动识别单图或批量")
    public Mono<R<?>> createTaskByModel(
            @CurrentUser Long userId,
            @PathVariable String modelName,
            @RequestPart("name") String name,
            @RequestPart(value = "opt_image", required = false) Mono<FilePart> optImage,
            @RequestPart(value = "sar_image", required = false) Mono<FilePart> sarImage,
            @RequestPart(value = "zip_file", required = false) Mono<FilePart> zipFile) {

        // 有 zip_file → 批量，否则 → 单图
        return zipFile
                .flatMap(zf -> taskService.createBatchTask(userId, name, modelName, zf))
                .<R<?>>map(R::created)
                .switchIfEmpty(
                    Mono.zip(optImage, sarImage)
                        .flatMap(tuple -> taskService.createSingleTask(userId, name, modelName, tuple.getT1(), tuple.getT2()))
                        .map(R::created)
                );
    }
}
