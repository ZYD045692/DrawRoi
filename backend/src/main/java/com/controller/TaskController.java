package com.controller;

import com.annotation.CurrentUser;
import com.entity.vo.*;
import com.service.TaskService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.core.io.Resource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.codec.multipart.FilePart;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Mono;

@RestController
@RequestMapping("/tasks")
@Tag(name = "检测任务", description = "单图/批量检测任务管理")
@RequiredArgsConstructor
public class TaskController {

    private final TaskService taskService;

    @PostMapping(value = "/single", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @Operation(summary = "创建单图检测任务")
    public Mono<R<EditTask>> createSingleTask(@CurrentUser Long userId,
                                               @RequestPart("name") String name,
                                               @RequestPart("model") String model,
                                               @RequestPart("opt_image") Mono<FilePart> optImage,
                                               @RequestPart("sar_image") Mono<FilePart> sarImage) {
        return Mono.zip(optImage, sarImage)
                .flatMap(tuple -> taskService.createSingleTask(userId, name, model, tuple.getT1(), tuple.getT2()))
                .map(R::created);
    }

    @PostMapping(value = "/batch", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @Operation(summary = "创建批量检测任务")
    public Mono<R<BatchEditTask>> createBatchTask(@CurrentUser Long userId,
                                                   @RequestPart("name") String name,
                                                   @RequestPart("model") String model,
                                                   @RequestPart("zip_file") Mono<FilePart> zipFile) {
        return zipFile.flatMap(zf -> taskService.createBatchTask(userId, name, model, zf))
                .map(R::created);
    }

    @GetMapping("/{id}")
    @Operation(summary = "查询任务详情")
    public Mono<R<Object>> getTaskDetail(@PathVariable Long id) {
        return taskService.getTaskDetail(id).map(R::ok);
    }

    @GetMapping("/{id}/status")
    @Operation(summary = "轮询任务状态")
    public Mono<R<TaskStatusResponse>> getTaskStatus(@PathVariable Long id) {
        return taskService.getTaskStatus(id).map(R::ok);
    }

    @GetMapping
    @Operation(summary = "查询任务历史列表")
    public Mono<R<PageResult<Object>>> listTasks(@CurrentUser Long userId,
                                                  @RequestParam(defaultValue = "1") int page,
                                                  @RequestParam(defaultValue = "20") int pageSize,
                                                  @RequestParam(defaultValue = "all") String taskType,
                                                  @RequestParam(required = false) Integer status,
                                                  @RequestParam(required = false) String keyword,
                                                  @RequestParam(defaultValue = "createdAt") String sortBy,
                                                  @RequestParam(defaultValue = "desc") String sortOrder) {
        return taskService.listTasks(userId, page, pageSize, taskType, status, keyword, sortBy, sortOrder)
                .map(R::ok);
    }

    @DeleteMapping("/{id}")
    @Operation(summary = "删除任务")
    public Mono<R<Void>> deleteTask(@CurrentUser Long userId, @PathVariable Long id) {
        return taskService.deleteTask(userId, id).then(Mono.just(R.ok()));
    }

    @GetMapping("/{id}/download")
    @Operation(summary = "下载单任务检测结果")
    public Mono<ResponseEntity<Resource>> downloadSingle(@CurrentUser Long userId,
                                                          @PathVariable Long id,
                                                          @RequestParam(defaultValue = "result") String type) {
        if ("all".equals(type)) {
            return taskService.getBatchDownloadResource(id)
                    .map(resource -> ResponseEntity.ok()
                            .contentType(MediaType.APPLICATION_OCTET_STREAM)
                            .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"task_" + id + ".zip\"")
                            .body(resource));
        }
        return taskService.getSingleDownloadResource(id, type)
                .map(resource -> ResponseEntity.ok()
                        .contentType(MediaType.IMAGE_PNG)
                        .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"result.png\"")
                        .body(resource));
    }

    @GetMapping("/{id}/download/batch")
    @Operation(summary = "下载批量任务结果")
    public Mono<ResponseEntity<Resource>> downloadBatch(@CurrentUser Long userId,
                                                         @PathVariable Long id) {
        return taskService.getBatchDownloadResource(id)
                .map(resource -> ResponseEntity.ok()
                        .contentType(MediaType.APPLICATION_OCTET_STREAM)
                        .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"batch_" + id + ".zip\"")
                        .body(resource));
    }
}
