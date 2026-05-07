package com.controller;

import com.entity.Model;
import com.entity.vo.EditModel;
import com.entity.vo.PageResult;
import com.entity.vo.R;
import com.entity.vo.RefreshTokenRequest;
import com.service.AdminService;
import com.service.ModelService;
import com.annotation.CurrentUser;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.Data;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Mono;

import java.util.List;

@RestController
@RequestMapping("/admin")
@Tag(name = "管理员模块", description = "管理员用户管理、任务管理、系统统计")
@RequiredArgsConstructor
public class AdminController {

    private final AdminService adminService;
    private final ModelService modelService;

    @PostMapping("/login")
    @Operation(summary = "管理员登录")
    public Mono<R<AdminAuthResponse>> login(@RequestBody AdminLoginRequest req) {
        return adminService.login(req.getEmail(), req.getPassword())
                .map(R::ok);
    }

    @PostMapping("/logout")
    @Operation(summary = "管理员退出")
    public Mono<R<Void>> logout() {
        return Mono.just(R.ok());
    }

    @PostMapping("/refresh")
    @Operation(summary = "刷新管理员访问令牌")
    public Mono<R<AdminAuthResponse>> refresh(@RequestBody RefreshTokenRequest req) {
        return adminService.refreshToken(req.getRefreshToken())
                .map(R::ok);
    }

    @GetMapping("/me")
    @Operation(summary = "获取当前管理员信息")
    public Mono<R<AdminProfileResponse>> getProfile(@CurrentUser Long adminId) {
        return adminService.getAdminProfile(adminId).map(R::ok);
    }

    @PutMapping("/me")
    @Operation(summary = "更新当前管理员信息")
    public Mono<R<AdminProfileResponse>> updateProfile(
            @CurrentUser Long adminId,
            @RequestBody UpdateAdminRequest req) {
        return adminService.updateAdminProfile(adminId, req.getAvatar()).map(R::ok);
    }

    @GetMapping("/users")
    @Operation(summary = "获取用户列表")
    public Mono<R<com.entity.vo.PageResult<AdminUserInfo>>> getUserList(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int pageSize,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) String sortBy,
            @RequestParam(required = false, defaultValue = "desc") String sortOrder) {
        return adminService.getUserList(page, pageSize, keyword, sortBy, sortOrder)
                .map(R::ok);
    }

    @GetMapping("/tasks")
    @Operation(summary = "获取所有任务列表")
    public Mono<R<com.entity.vo.PageResult<AdminTaskInfo>>> getAllTaskList(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int pageSize,
            @RequestParam(required = false) Long userId,
            @RequestParam(required = false) String taskType,
            @RequestParam(required = false) Integer status,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) Long id,
            @RequestParam(required = false) String modelName,
            @RequestParam(required = false) String sortBy,
            @RequestParam(required = false, defaultValue = "desc") String sortOrder) {
        return adminService.getAllTaskList(page, pageSize, userId, taskType, status, keyword, id, modelName, sortBy, sortOrder)
                .map(R::ok);
    }

    @GetMapping("/tasks/{id}")
    @Operation(summary = "获取任务详情")
    public Mono<R<AdminTaskInfo>> getTaskDetail(@PathVariable Long id) {
        return adminService.getTaskDetail(id).map(R::ok);
    }

    @GetMapping("/tasks/{id}/details")
    @Operation(summary = "获取任务详情记录列表")
    public Mono<R<List<AdminTaskDetail>>> getTaskDetails(@PathVariable Long id) {
        return adminService.getTaskDetails(id).map(R::ok);
    }

    @DeleteMapping("/tasks/{id}")
    @Operation(summary = "删除任务")
    public Mono<R<Void>> deleteTask(@PathVariable Long id) {
        return adminService.deleteTask(id).then(Mono.just(R.ok()));
    }

    @GetMapping("/tasks/{id}/download")
    @Operation(summary = "下载单任务结果")
    public Mono<org.springframework.core.io.Resource> downloadTaskResult(
            @PathVariable Long id,
            @RequestParam(defaultValue = "result") String type) {
        return adminService.downloadTaskResult(id, type);
    }

    @GetMapping("/tasks/{id}/download/batch")
    @Operation(summary = "下载批量任务结果")
    public Mono<org.springframework.core.io.Resource> downloadBatchResult(@PathVariable Long id) {
        return adminService.downloadBatchResult(id);
    }

    @PostMapping("/tasks/download/batch")
    @Operation(summary = "批量下载多个任务结果")
    public Mono<org.springframework.core.io.Resource> downloadMultipleTasks(@RequestBody BatchDownloadRequest req) {
        return adminService.downloadMultipleTasks(req.getTaskIds());
    }

    @GetMapping("/stats")
    @Operation(summary = "获取系统统计信息")
    public Mono<R<SystemStats>> getSystemStats() {
        return adminService.getSystemStats().map(R::ok);
    }

    @PostMapping("/tasks/{taskId}/details/{detailId}/mark")
    @Operation(summary = "标记/取消标记错误结果")
    public Mono<R<Void>> markDetail(
            @CurrentUser Long adminId,
            @PathVariable Long taskId,
            @PathVariable Long detailId,
            @RequestBody MarkRequest req) {
        return adminService.markDetail(adminId, taskId, detailId, req.getRemark())
                .then(Mono.just(R.ok()));
    }

    @DeleteMapping("/tasks/{taskId}/details/{detailId}/mark")
    @Operation(summary = "取消标记错误结果")
    public Mono<R<Void>> unmarkDetail(
            @PathVariable Long taskId,
            @PathVariable Long detailId) {
        return adminService.unmarkDetail(detailId)
                .then(Mono.just(R.ok()));
    }

    @GetMapping("/tasks/{taskId}/marks")
    @Operation(summary = "获取任务的标记列表")
    public Mono<R<List<AdminTaskDetail>>> getMarkedDetails(@PathVariable Long taskId) {
        return adminService.getMarkedDetails(taskId).map(R::ok);
    }

    @PostMapping("/tasks/batch-mark")
    @Operation(summary = "批量标记任务的所有详情")
    public Mono<R<Integer>> batchMarkTasks(
            @CurrentUser Long adminId,
            @RequestBody BatchMarkRequest req) {
        return adminService.batchMarkTasks(adminId, req.getTaskIds())
                .map(R::ok);
    }

    @PostMapping("/marks/download")
    @Operation(summary = "下载标记的错误结果")
    public Mono<org.springframework.core.io.Resource> downloadMarkedResults(@RequestBody MarkDownloadRequest req) {
        return adminService.downloadMarkedResults(req.getDetailIds());
    }

    @GetMapping("/marks")
    @Operation(summary = "获取所有标记记录")
    public Mono<R<PageResult<MarkedItemVo>>> getAllMarks(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int pageSize,
            @RequestParam(required = false) String taskName,
            @RequestParam(required = false) String modelName) {
        return adminService.getAllMarks(page, pageSize, taskName, modelName).map(R::ok);
    }

    // ==================== 模型管理 ====================

    @GetMapping("/models")
    @Operation(summary = "获取模型列表")
    public Mono<R<PageResult<EditModel>>> getModelList(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int pageSize,
            @RequestParam(required = false) String keyword) {
        return modelService.listAllModels(page, pageSize, keyword).map(R::ok);
    }

    @PostMapping("/models")
    @Operation(summary = "创建模型")
    public Mono<R<EditModel>> createModel(@RequestBody ModelRequest req) {
        Model model = new Model();
        model.setName(req.getName());
        model.setDescription(req.getDescription());
        model.setStatus(req.getStatus());
        model.setEndpointUrl(req.getEndpointUrl());
        model.setBatchSize(req.getBatchSize());
        return modelService.createModel(model)
                .map(m -> {
                    EditModel em = new EditModel();
                    em.setId(m.getId());
                    em.setName(m.getName());
                    em.setDescription(m.getDescription());
                    em.setStatus(m.getStatus());
                    em.setBatchSize(m.getBatchSize());
                    em.setEndpointUrl(m.getEndpointUrl());
                    return em;
                })
                .map(R::created);
    }

    @PutMapping("/models/{id}")
    @Operation(summary = "更新模型")
    public Mono<R<EditModel>> updateModel(@PathVariable Long id, @RequestBody ModelRequest req) {
        Model model = new Model();
        model.setName(req.getName());
        model.setDescription(req.getDescription());
        model.setStatus(req.getStatus());
        model.setEndpointUrl(req.getEndpointUrl());
        model.setBatchSize(req.getBatchSize());
        return modelService.updateModel(id, model)
                .map(m -> {
                    EditModel em = new EditModel();
                    em.setId(m.getId());
                    em.setName(m.getName());
                    em.setDescription(m.getDescription());
                    em.setStatus(m.getStatus());
                    em.setBatchSize(m.getBatchSize());
                    em.setEndpointUrl(m.getEndpointUrl());
                    return em;
                })
                .map(R::ok);
    }

    @DeleteMapping("/models/{id}")
    @Operation(summary = "删除模型")
    public Mono<R<Void>> deleteModel(@PathVariable Long id) {
        return modelService.deleteModel(id).then(Mono.just(R.ok()));
    }

    @Data
    public static class ModelRequest {
        private String name;
        private String description;
        private Integer status;
        private Integer batchSize;
        private String endpointUrl;
    }

    @Data
    public static class AdminLoginRequest {
        private String email;
        private String password;
    }

    @Data
    public static class AdminAuthResponse {
        private String id;
        private String name;
        private String email;
        private String avatar;
        private Integer role;
        private String token;
        private String refreshToken;
    }

    @Data
    public static class AdminProfileResponse {
        private String id;
        private String name;
        private String email;
        private String avatar;
        private Integer role;
    }

    @Data
    public static class UpdateAdminRequest {
        private String avatar;
    }

    @Data
    public static class BatchDownloadRequest {
        private List<Long> taskIds;
    }

    @Data
    public static class AdminUserInfo {
        private String id;
        private String name;
        private String firstName;
        private String lastName;
        private String email;
        private String avatar;
        private String createdAt;
        private long taskCount;
    }

    @Data
    public static class AdminTaskInfo {
        private Long id;
        private String userId;
        private String userName;
        private String userEmail;
        private String name;
        private String taskType;
        private String model;
        private Integer status;
        private Integer totalCount;
        private Integer processedCount;
        private String createdAt;
        private String completedAt;
    }

    @Data
    public static class AdminTaskDetail {
        private Long id;
        private Long taskId;
        private String name;
        private String optImageUrl;
        private String sarImageUrl;
        private String resultUrl;
        private String resultHeatmapUrl;
        private Integer status;
        private String errorMessage;
        private Boolean isMarked;
    }

    @Data
    public static class SystemStats {
        private long totalUsers;
        private long totalTasks;
        private long totalSingleTasks;
        private long totalBatchTasks;
        private long pendingTasks;
        private long processingTasks;
        private long completedTasks;
        private long failedTasks;
        private List<ModelUsageItem> modelUsage;
    }

    @Data
    public static class ModelUsageItem {
        private String modelName;
        private long count;
    }

    @Data
    public static class MarkRequest {
        private String remark;
    }

    @Data
    public static class MarkDownloadRequest {
        private List<Long> detailIds;
    }

    @Data
    public static class BatchMarkRequest {
        private List<Long> taskIds;
    }

    // ==================== 管理员管理 ====================

    @GetMapping("/adminlist")
    @Operation(summary = "获取管理员列表")
    public Mono<R<PageResult<AdminManagerInfo>>> getAdminList(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int pageSize,
            @RequestParam(required = false) String keyword) {
        return adminService.getAdminList(page, pageSize, keyword).map(R::ok);
    }

    @PostMapping("/createadmin")
    @Operation(summary = "新建管理员")
    public Mono<R<AdminManagerInfo>> createAdmin(
            @CurrentUser Long adminId,
            @RequestBody CreateAdminRequest req) {
        return adminService.createAdmin(adminId, req.getName(), req.getEmail(), req.getPassword())
                .map(R::created);
    }

    @DeleteMapping("/deleteadmin/{id}")
    @Operation(summary = "删除管理员")
    public Mono<R<Void>> deleteAdmin(
            @CurrentUser Long adminId,
            @PathVariable Long id) {
        return adminService.deleteAdmin(adminId, id).then(Mono.just(R.ok()));
    }

    @Data
    public static class AdminManagerInfo {
        private String id;
        private String name;
        private String email;
        private String avatar;
        private Integer role;
        private String createdAt;
    }

    @Data
    public static class CreateAdminRequest {
        private String name;
        private String email;
        private String password;
    }

    @Data
    public static class MarkedItemVo {
        private Long markId;
        private Long detailId;
        private Long taskId;
        private String taskName;
        private String userName;
        private String detailName;
        private String optImageUrl;
        private String sarImageUrl;
        private String resultUrl;
        private String resultHeatmapUrl;
        private String remark;
        private String modelName;
        private String createdAt;
    }
}
