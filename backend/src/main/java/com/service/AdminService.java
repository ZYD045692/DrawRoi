package com.service;

import com.controller.AdminController;
import com.dao.AdminUserRepository;
import com.dao.ModelRepository;
import com.dao.TaskDetailMarkRepository;
import com.dao.TaskDetailRepository;
import com.dao.TaskRepository;
import com.dao.UserRepository;
import com.entity.AdminUser;
import com.entity.Task;
import com.entity.TaskDetail;
import com.entity.TaskDetailMark;
import com.entity.User;
import com.entity.vo.PageResult;
import java.util.Map;
import java.util.stream.Collectors;
import com.exception.BusinessException;
import com.utils.JwtUtil;
import com.utils.PasswordUtil;
import lombok.RequiredArgsConstructor;
import org.springframework.core.io.Resource;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.time.format.DateTimeFormatter;
import java.util.List;

@Service
@RequiredArgsConstructor
public class AdminService {

    private final AdminUserRepository adminUserRepository;
    private final UserRepository userRepository;
    private final TaskRepository taskRepository;
    private final TaskDetailRepository taskDetailRepository;
    private final TaskDetailMarkRepository taskDetailMarkRepository;
    private final ModelRepository modelRepository;
    private final TaskService taskService;
    private final FileService fileService;
    private final PasswordUtil passwordUtil;
    private final JwtUtil jwtUtil;
    private final TransactionTemplate transactionTemplate;

    private static final DateTimeFormatter DATE_FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    public Mono<AdminController.AdminAuthResponse> login(String email, String password) {
        return Mono.fromCallable(() -> adminUserRepository.findByEmail(email).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .map(admin -> {
                    if (admin == null) {
                        throw new BusinessException(401, "邮箱或密码错误");
                    }
                    if (!passwordUtil.verify(password, admin.getPasswordHash())) {
                        throw new BusinessException(401, "邮箱或密码错误");
                    }
                    AdminController.AdminAuthResponse resp = new AdminController.AdminAuthResponse();
                    resp.setId(String.valueOf(admin.getId()));
                    resp.setName(admin.getName());
                    resp.setEmail(admin.getEmail());
                    resp.setAvatar(admin.getAvatarUrl());
                    resp.setRole(admin.getRole());
                    resp.setToken(jwtUtil.generateAdminToken(admin.getId()));
                    resp.setRefreshToken(jwtUtil.generateRefreshToken(admin.getId()));
                    return resp;
                });
    }

    public Mono<AdminController.AdminAuthResponse> refreshToken(String refreshToken) {
        return Mono.fromCallable(() -> {
            if (!jwtUtil.validateToken(refreshToken)) {
                throw new BusinessException(401, "Refresh Token 无效或已过期");
            }
            Long adminId = jwtUtil.getUserIdFromToken(refreshToken);
            AdminUser admin = adminUserRepository.findById(adminId).orElse(null);
            if (admin == null) {
                throw new BusinessException(401, "管理员不存在");
            }
            AdminController.AdminAuthResponse resp = new AdminController.AdminAuthResponse();
            resp.setId(String.valueOf(admin.getId()));
            resp.setName(admin.getName());
            resp.setEmail(admin.getEmail());
            resp.setAvatar(admin.getAvatarUrl());
            resp.setRole(admin.getRole());
            resp.setToken(jwtUtil.generateAdminToken(admin.getId()));
            resp.setRefreshToken(null);
            return resp;
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<AdminController.AdminProfileResponse> getAdminProfile(Long adminId) {
        return Mono.fromCallable(() -> adminUserRepository.findById(adminId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .map(admin -> {
                    if (admin == null) throw new BusinessException(404, "管理员不存在");
                    AdminController.AdminProfileResponse resp = new AdminController.AdminProfileResponse();
                    resp.setId(String.valueOf(admin.getId()));
                    resp.setName(admin.getName());
                    resp.setEmail(admin.getEmail());
                    resp.setAvatar(admin.getAvatarUrl());
                    resp.setRole(admin.getRole());
                    return resp;
                });
    }

    public Mono<AdminController.AdminProfileResponse> updateAdminProfile(Long adminId, String avatar) {
        return Mono.fromCallable(() -> adminUserRepository.findById(adminId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(admin -> {
                    if (admin == null) return Mono.error(new BusinessException(404, "管理员不存在"));
                    if (avatar != null) admin.setAvatarUrl(avatar);
                    return Mono.fromCallable(() -> adminUserRepository.save(admin))
                            .subscribeOn(Schedulers.boundedElastic())
                            .map(saved -> {
                                AdminController.AdminProfileResponse resp = new AdminController.AdminProfileResponse();
                                resp.setId(String.valueOf(saved.getId()));
                                resp.setName(saved.getName());
                                resp.setEmail(saved.getEmail());
                                resp.setAvatar(saved.getAvatarUrl());
                                resp.setRole(saved.getRole());
                                return resp;
                            });
                });
    }

    public Mono<PageResult<AdminController.AdminUserInfo>> getUserList(
            int page, int pageSize, String keyword, String sortBy, String sortOrder) {
        return Mono.fromCallable(() -> {
            Sort sort = Sort.by(Sort.Direction.ASC, "id");
            Pageable pageable = PageRequest.of(page - 1, pageSize, sort);

            Page<User> userPage;
            if (keyword != null && !keyword.isEmpty()) {
                userPage = userRepository.findByNameContainingOrEmailContaining(keyword, keyword, pageable);
            } else {
                userPage = userRepository.findAll(pageable);
            }

            List<AdminController.AdminUserInfo> list = userPage.getContent().stream()
                    .map(this::toAdminUserInfo)
                    .toList();

            return PageResult.of(list, page, pageSize, userPage.getTotalElements());
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<PageResult<AdminController.AdminTaskInfo>> getAllTaskList(
            int page, int pageSize, Long userId, String taskType, Integer status,
            String keyword, Long id, String modelName, String sortBy, String sortOrder) {
        return Mono.fromCallable(() -> {
            Pageable pageable = PageRequest.of(page - 1, pageSize, Sort.by(Sort.Direction.DESC, "createdAt"));

            String mn = (modelName != null && !modelName.isEmpty()) ? modelName : null;
            Page<Task> taskPage;
            if (userId != null) {
                taskPage = taskRepository.findByFilters(userId, taskType, status, keyword, id, mn, pageable);
            } else {
                taskPage = taskRepository.findByFiltersAllUsers(taskType, status, keyword, id, mn, pageable);
            }

            List<AdminController.AdminTaskInfo> list = taskPage.getContent().stream()
                    .map(this::toAdminTaskInfo)
                    .toList();

            return PageResult.of(list, page, pageSize, taskPage.getTotalElements());
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<AdminController.AdminTaskInfo> getTaskDetail(Long taskId) {
        return Mono.fromCallable(() -> taskRepository.findById(taskId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(task -> {
                    if (task == null) return Mono.error(new BusinessException(404, "任务不存在"));
                    return Mono.just(toAdminTaskInfo(task));
                });
    }

    public Mono<List<AdminController.AdminTaskDetail>> getTaskDetails(Long taskId) {
        return Mono.fromCallable(() -> {
            List<TaskDetail> details = taskDetailRepository.findByTaskId(taskId);
            List<Long> detailIds = details.stream().map(TaskDetail::getId).toList();
            List<Long> markedIds = taskDetailMarkRepository.findByTaskDetailIdIn(detailIds)
                    .stream().map(TaskDetailMark::getTaskDetailId).toList();
            return details.stream()
                    .map(d -> toAdminTaskDetail(d, markedIds.contains(d.getId())))
                    .toList();
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<Void> deleteTask(Long taskId) {
        return fileService.deleteTaskFiles(taskId)
                .then(Mono.fromCallable(() -> {
                    transactionTemplate.execute(status -> {
                        List<Long> detailIds = taskDetailRepository.findByTaskId(taskId)
                                .stream().map(TaskDetail::getId).toList();
                        if (!detailIds.isEmpty()) {
                            List<TaskDetailMark> marks = taskDetailMarkRepository.findByTaskDetailIdIn(detailIds);
                            if (!marks.isEmpty()) taskDetailMarkRepository.deleteAll(marks);
                        }
                        taskDetailRepository.deleteByTaskId(taskId);
                        taskRepository.deleteById(taskId);
                        return null;
                    });
                    return null;
                }).subscribeOn(Schedulers.boundedElastic())).then();
    }

    public Mono<Resource> downloadTaskResult(Long taskId, String type) {
        return taskService.getSingleDownloadResource(taskId, type);
    }

    public Mono<Resource> downloadBatchResult(Long taskId) {
        return taskService.getBatchDownloadResource(taskId);
    }

    public Mono<Resource> downloadMultipleTasks(List<Long> taskIds) {
        return Mono.error(new BusinessException(501, "批量下载功能开发中"));
    }

    public Mono<Void> markDetail(Long adminId, Long taskId, Long detailId, String remark) {
        return Mono.fromCallable(() -> {
            TaskDetail detail = taskDetailRepository.findById(detailId).orElse(null);
            if (detail == null || !detail.getTaskId().equals(taskId)) {
                throw new BusinessException(404, "记录不存在");
            }
            taskDetailMarkRepository.findByTaskDetailId(detailId).ifPresentOrElse(
                mark -> { /* already marked, do nothing */ },
                () -> {
                    TaskDetailMark mark = new TaskDetailMark();
                    mark.setTaskDetailId(detailId);
                    mark.setTaskId(taskId);
                    mark.setMarkedBy(adminId);
                    mark.setRemark(remark);
                    taskDetailMarkRepository.save(mark);
                }
            );
            return null;
        }).subscribeOn(Schedulers.boundedElastic()).then();
    }

    public Mono<Integer> batchMarkTasks(Long adminId, List<Long> taskIds) {
        return Mono.fromCallable(() -> {
            int count = 0;
            for (Long taskId : taskIds) {
                List<TaskDetail> details = taskDetailRepository.findByTaskId(taskId);
                List<Long> detailIds = details.stream().map(TaskDetail::getId).toList();
                List<Long> alreadyMarked = taskDetailMarkRepository.findByTaskDetailIdIn(detailIds)
                        .stream().map(TaskDetailMark::getTaskDetailId).toList();
                for (TaskDetail detail : details) {
                    if (!alreadyMarked.contains(detail.getId())) {
                        TaskDetailMark mark = new TaskDetailMark();
                        mark.setTaskDetailId(detail.getId());
                        mark.setTaskId(taskId);
                        mark.setMarkedBy(adminId);
                        taskDetailMarkRepository.save(mark);
                        count++;
                    }
                }
            }
            return count;
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<Void> unmarkDetail(Long detailId) {
        return Mono.fromCallable(() -> {
            taskDetailMarkRepository.findByTaskDetailId(detailId).ifPresent(mark -> {
                taskDetailMarkRepository.delete(mark);
            });
            return null;
        }).subscribeOn(Schedulers.boundedElastic()).then();
    }

    public Mono<List<AdminController.AdminTaskDetail>> getMarkedDetails(Long taskId) {
        return Mono.fromCallable(() -> {
            List<TaskDetailMark> marks = taskDetailMarkRepository.findByTaskId(taskId);
            List<Long> detailIds = marks.stream().map(TaskDetailMark::getTaskDetailId).toList();
            List<TaskDetail> details = taskDetailRepository.findAllById(detailIds);
            return details.stream().map(d -> toAdminTaskDetail(d, true)).toList();
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<Resource> downloadMarkedResults(List<Long> detailIds) {
        return Mono.fromCallable(() -> {
            List<TaskDetail> details = taskDetailRepository.findAllById(detailIds);
            if (details.isEmpty()) {
                throw new BusinessException(400, "没有要下载的记录");
            }
            Map<Long, String> taskNames = details.stream()
                    .map(TaskDetail::getTaskId)
                    .distinct()
                    .collect(Collectors.toMap(id -> id, id -> taskRepository.findById(id).map(Task::getName).orElse(String.valueOf(id))));
            return Map.entry(details, taskNames);
        }).flatMap(entry -> fileService.createMarkedResultsZip(entry.getKey(), entry.getValue())).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<PageResult<AdminController.MarkedItemVo>> getAllMarks(
            int page, int pageSize, String taskName, String modelName) {
        return Mono.fromCallable(() -> {
            Pageable pageable = PageRequest.of(page - 1, pageSize, Sort.by(Sort.Direction.DESC, "createdAt"));
            Page<TaskDetailMark> markPage = taskDetailMarkRepository.findByFilters(
                    taskName != null && !taskName.isEmpty() ? taskName : null,
                    modelName != null && !modelName.isEmpty() ? modelName : null,
                    pageable);

            List<AdminController.MarkedItemVo> list = markPage.getContent().stream().map(mark -> {
                AdminController.MarkedItemVo vo = new AdminController.MarkedItemVo();
                vo.setMarkId(mark.getId());
                vo.setDetailId(mark.getTaskDetailId());
                vo.setTaskId(mark.getTaskId());
                vo.setRemark(mark.getRemark());
                vo.setCreatedAt(mark.getCreatedAt() != null ? mark.getCreatedAt().format(DATE_FORMATTER) : null);

                taskDetailRepository.findById(mark.getTaskDetailId()).ifPresent(detail -> {
                    vo.setDetailName(detail.getName());
                    vo.setOptImageUrl(detail.getOptImageUrl());
                    vo.setSarImageUrl(detail.getSarImageUrl());
                    vo.setResultUrl(detail.getResultUrl());
                    vo.setResultHeatmapUrl(detail.getResultHeatmapUrl());
                });

                taskRepository.findById(mark.getTaskId()).ifPresent(task -> {
                    vo.setTaskName(task.getName());
                    modelRepository.findById(task.getModelId()).ifPresent(model -> {
                        vo.setModelName(model.getName());
                    });
                });

                userRepository.findById(mark.getMarkedBy()).ifPresent(user -> {
                    vo.setUserName(user.getName());
                });

                return vo;
            }).toList();

            return PageResult.of(list, page, pageSize, markPage.getTotalElements());
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<AdminController.SystemStats> getSystemStats() {
        return Mono.fromCallable(() -> {
            long totalUsers = userRepository.count();
            long totalTasks = taskRepository.count();
            long totalSingleTasks = taskRepository.countByTaskType("single");
            long totalBatchTasks = taskRepository.countByTaskType("batch");
            long pendingTasks = taskRepository.countByStatus(0);
            long processingTasks = taskRepository.countByStatus(1);
            long completedTasks = taskRepository.countByStatus(2);
            long failedTasks = taskRepository.countByStatus(3);

            AdminController.SystemStats stats = new AdminController.SystemStats();
            stats.setTotalUsers(totalUsers);
            stats.setTotalTasks(totalTasks);
            stats.setTotalSingleTasks(totalSingleTasks);
            stats.setTotalBatchTasks(totalBatchTasks);
            stats.setPendingTasks(pendingTasks);
            stats.setProcessingTasks(processingTasks);
            stats.setCompletedTasks(completedTasks);
            stats.setFailedTasks(failedTasks);

            List<AdminController.ModelUsageItem> modelUsage = taskRepository.countTasksGroupByModelName().stream()
                    .map(row -> {
                        AdminController.ModelUsageItem item = new AdminController.ModelUsageItem();
                        item.setModelName((String) row[0]);
                        item.setCount((long) row[1]);
                        return item;
                    })
                    .toList();
            stats.setModelUsage(modelUsage);

            return stats;
        }).subscribeOn(Schedulers.boundedElastic());
    }

    // ==================== 管理员管理 ====================

    public Mono<PageResult<AdminController.AdminManagerInfo>> getAdminList(
            int page, int pageSize, String keyword) {
        return Mono.fromCallable(() -> {
            Pageable pageable = PageRequest.of(page - 1, pageSize, Sort.by(Sort.Direction.ASC, "id"));
            Page<AdminUser> adminPage;
            if (keyword != null && !keyword.isEmpty()) {
                adminPage = adminUserRepository.findByNameContainingOrEmailContaining(keyword, keyword, pageable);
            } else {
                adminPage = adminUserRepository.findAll(pageable);
            }
            List<AdminController.AdminManagerInfo> list = adminPage.getContent().stream()
                    .map(this::toAdminManagerInfo)
                    .toList();
            return PageResult.of(list, page, pageSize, adminPage.getTotalElements());
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<AdminController.AdminManagerInfo> createAdmin(Long currentAdminId, String name, String email, String password) {
        return Mono.fromCallable(() -> {
            AdminUser current = adminUserRepository.findById(currentAdminId).orElse(null);
            if (current == null || !Integer.valueOf(1).equals(current.getRole())) {
                throw new BusinessException(403, "仅超级管理员可新建管理员");
            }
            if (adminUserRepository.existsByEmail(email)) {
                throw new BusinessException(400, "邮箱已存在");
            }
            AdminUser admin = new AdminUser();
            admin.setName(name);
            admin.setEmail(email);
            admin.setPasswordHash(password);
            admin.setRole(0);
            AdminUser saved = adminUserRepository.save(admin);
            return toAdminManagerInfo(saved);
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<Void> deleteAdmin(Long currentAdminId, Long targetId) {
        return Mono.fromCallable(() -> {
            AdminUser target = adminUserRepository.findById(targetId).orElse(null);
            if (target == null) {
                throw new BusinessException(404, "管理员不存在");
            }
            AdminUser current = adminUserRepository.findById(currentAdminId).orElse(null);
            if (current == null || !Integer.valueOf(1).equals(current.getRole())) {
                throw new BusinessException(403, "仅超级管理员可删除管理员");
            }
            if (Integer.valueOf(1).equals(target.getRole())) {
                throw new BusinessException(400, "不能删除超级管理员");
            }
            adminUserRepository.deleteById(targetId);
            return null;
        }).subscribeOn(Schedulers.boundedElastic()).then();
    }

    private AdminController.AdminManagerInfo toAdminManagerInfo(AdminUser admin) {
        AdminController.AdminManagerInfo info = new AdminController.AdminManagerInfo();
        info.setId(String.valueOf(admin.getId()));
        info.setName(admin.getName());
        info.setEmail(admin.getEmail());
        info.setAvatar(admin.getAvatarUrl());
        info.setRole(admin.getRole());
        info.setCreatedAt(admin.getCreatedAt() != null ? admin.getCreatedAt().format(DATE_FORMATTER) : null);
        return info;
    }

    private AdminController.AdminUserInfo toAdminUserInfo(User user) {
        AdminController.AdminUserInfo info = new AdminController.AdminUserInfo();
        info.setId(String.valueOf(user.getId()));
        info.setName(user.getName());
        info.setFirstName(user.getFirstName());
        info.setLastName(user.getLastName());
        info.setEmail(user.getEmail());
        info.setAvatar(user.getAvatarUrl());
        info.setCreatedAt(user.getCreatedAt() != null ? user.getCreatedAt().format(DATE_FORMATTER) : null);
        info.setTaskCount(taskRepository.countByUserId(user.getId()));
        return info;
    }

    private AdminController.AdminTaskInfo toAdminTaskInfo(Task task) {
        AdminController.AdminTaskInfo info = new AdminController.AdminTaskInfo();
        info.setId(task.getId());
        info.setUserId(String.valueOf(task.getUserId()));
        info.setName(task.getName());
        info.setTaskType(task.getTaskType());
        info.setStatus(task.getStatus());
        info.setTotalCount(task.getTotalCount());
        info.setProcessedCount(task.getProcessedCount());
        info.setCreatedAt(task.getCreatedAt() != null ? task.getCreatedAt().format(DATE_FORMATTER) : null);
        info.setCompletedAt(task.getCompletedAt() != null ? task.getCompletedAt().format(DATE_FORMATTER) : null);

        userRepository.findById(task.getUserId()).ifPresent(user -> {
            info.setUserName(user.getName());
            info.setUserEmail(user.getEmail());
        });

        modelRepository.findById(task.getModelId()).ifPresent(model -> {
            info.setModel(model.getName());
        });

        return info;
    }

    private AdminController.AdminTaskDetail toAdminTaskDetail(TaskDetail detail, boolean isMarked) {
        AdminController.AdminTaskDetail info = new AdminController.AdminTaskDetail();
        info.setId(detail.getId());
        info.setTaskId(detail.getTaskId());
        info.setName(detail.getName());
        info.setOptImageUrl(detail.getOptImageUrl());
        info.setSarImageUrl(detail.getSarImageUrl());
        info.setResultUrl(detail.getResultUrl());
        info.setResultHeatmapUrl(detail.getResultHeatmapUrl());
        info.setStatus(detail.getStatus());
        info.setErrorMessage(detail.getErrorMessage());
        info.setIsMarked(isMarked);
        return info;
    }
}
