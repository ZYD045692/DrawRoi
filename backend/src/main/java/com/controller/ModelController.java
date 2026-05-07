package com.controller;

import com.entity.vo.EditModel;
import com.entity.vo.R;
import com.service.ModelService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import reactor.core.publisher.Mono;

import java.util.List;

@RestController
@RequestMapping("/models")
@Tag(name = "模型管理", description = "AI 模型列表")
@RequiredArgsConstructor
public class ModelController {

    private final ModelService modelService;

    @GetMapping
    @Operation(summary = "获取可用模型列表")
    public Mono<R<List<EditModel>>> listModels() {
        return modelService.listOnlineModels().map(R::ok);
    }
}
