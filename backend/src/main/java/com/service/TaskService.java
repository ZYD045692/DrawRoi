package com.service;

import com.dao.TaskDetailRepository;
import com.dao.TaskRepository;
import com.entity.Model;
import com.entity.Task;
import com.entity.TaskDetail;
import com.entity.vo.*;
import com.config.AppConfig;
import com.exception.BusinessException;
import com.utils.FileUtil;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.http.codec.multipart.FilePart;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.nio.file.Path;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class TaskService {

    private final TaskRepository taskRepository;
    private final TaskDetailRepository taskDetailRepository;
    private final ModelService modelService;
    private final FileService fileService;
    private final TaskSimulator taskSimulator;
    private final AppConfig appConfig;
    private final TransactionTemplate transactionTemplate;

    private static final DateTimeFormatter DATE_FORMATTER = DateTimeFormatter.ofPattern("yyyy/M/d HH:mm:ss");

    private Integer convertStatus(Integer backendStatus) {
        if (backendStatus == null) return 0;
        return switch (backendStatus) {
            case 0 -> 0;
            case 1 -> 1;
            case 2 -> 2;
            case 3 -> 3;
            default -> 0;
        };
    }

    public Mono<EditTask> createSingleTask(Long userId, String name, String modelName, FilePart optImage, FilePart sarImage) {
        return modelService.getModelByName(modelName)
                .flatMap(model -> {
                    Task task = new Task();
                    task.setUserId(userId);
                    task.setModelId(model.getId());
                    task.setName(name);
                    task.setTaskType("single");
                    task.setTotalCount(1);
                    task.setProcessedCount(0);
                    task.setStatus(0);

                    return Mono.fromCallable(() -> taskRepository.save(task))
                            .subscribeOn(Schedulers.boundedElastic())
                            .flatMap(savedTask -> {
                                Mono<String> optUrl = fileService.saveTaskImageAsWebp(optImage, savedTask.getId(), "opt", userId);
                                Mono<String> sarUrl = fileService.saveTaskImageAsWebp(sarImage, savedTask.getId(), "sar", userId);
                                return Mono.zip(optUrl, sarUrl)
                                        .flatMap(tuple -> {
                                            TaskDetail detail = new TaskDetail();
                                            detail.setTaskId(savedTask.getId());
                                            String optBaseName = optImage.filename();
                                            int dot = optBaseName.lastIndexOf('.');
                                            if (dot > 0) {
                                                optBaseName = optBaseName.substring(0, dot);
                                            }
                                            detail.setName(optBaseName);
                                            detail.setOptImageUrl(tuple.getT1());
                                            detail.setSarImageUrl(tuple.getT2());
                                            detail.setStatus(0);
                                            return Mono.fromCallable(() -> taskDetailRepository.save(detail))
                                                    .subscribeOn(Schedulers.boundedElastic())
                                                    .map(d -> toSingleEditTask(savedTask, model, d));
                                        });
                            })
                            .doOnNext(editTask -> taskSimulator.startSimulation(editTask.getId(), model));
                });
    }

    public Mono<BatchEditTask> createBatchTask(Long userId, String name, String modelName, FilePart zipFile) {
        return modelService.getModelByName(modelName)
                .flatMap(model -> {
                    Task task = new Task();
                    task.setUserId(userId);
                    task.setModelId(model.getId());
                    task.setName(name);
                    task.setTaskType("batch");
                    task.setProcessedCount(0);
                    task.setStatus(0);

                    return Mono.fromCallable(() -> taskRepository.save(task))
                            .subscribeOn(Schedulers.boundedElastic())
                            .flatMap(savedTask -> {
                                Path extractDir = fileService.getBatchBasePath()
                                        .resolve(String.valueOf(savedTask.getId()));
                                return FileUtil.ensureDirectory(extractDir)
                                        .then(FileUtil.unzip(zipFile, extractDir))
                                        .flatMap(dir -> fileService.convertBatchImagesToWebp(savedTask.getId(), dir, userId))
                                        .flatMap(infos -> {
                                            List<TaskDetail> details = new ArrayList<>();
                                            for (FileService.BatchImageInfo info : infos) {
                                                TaskDetail detail = new TaskDetail();
                                                detail.setTaskId(savedTask.getId());
                                                detail.setName(info.originalName());
                                                detail.setOptImageUrl("/pictures/opt/" + info.webpName());
                                                detail.setSarImageUrl("/pictures/sar/" + info.webpName());
                                                detail.setStatus(0);
                                                details.add(detail);
                                            }
                                            savedTask.setTotalCount(details.size());
                                            return Mono.fromCallable(() -> {
                                                transactionTemplate.execute(status -> {
                                                    taskRepository.save(savedTask);
                                                    taskDetailRepository.saveAll(details);
                                                    return null;
                                                });
                                                return details;
                                            }).subscribeOn(Schedulers.boundedElastic())
                                                    .map(d -> toBatchEditTask(savedTask, model, d));
                                        });
                            })
                            .doOnNext(batchTask -> taskSimulator.startSimulation(batchTask.getId(), model));
                });
    }

    public Mono<Object> getTaskDetail(Long taskId) {
        return Mono.fromCallable(() -> taskRepository.findById(taskId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(task -> {
                    if (task == null) return Mono.error(new BusinessException(404, "任务不存在"));
                    return modelService.getModelById(task.getModelId())
                            .flatMap(model -> {
                                if ("single".equals(task.getTaskType())) {
                                    return Mono.fromCallable(() -> taskDetailRepository.findByTaskId(task.getId()))
                                            .subscribeOn(Schedulers.boundedElastic())
                                            .map(details -> {
                                                if (details.isEmpty()) return toSingleEditTask(task, model, null);
                                                return toSingleEditTask(task, model, details.get(0));
                                            })
                                            .cast(Object.class);
                                } else {
                                    return Mono.fromCallable(() -> taskDetailRepository.findByTaskId(task.getId()))
                                            .subscribeOn(Schedulers.boundedElastic())
                                            .map(details -> toBatchEditTask(task, model, details))
                                            .cast(Object.class);
                                }
                            });
                });
    }

    public Mono<TaskStatusResponse> getTaskStatus(Long taskId) {
        return Mono.fromCallable(() -> taskRepository.findById(taskId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(task -> {
                    if (task == null) return Mono.error(new BusinessException(404, "任务不存在"));
                    TaskStatusResponse resp = new TaskStatusResponse();
                    resp.setId(task.getId());
                    resp.setStatus(convertStatus(task.getStatus()));
                    resp.setProcessedCount(task.getProcessedCount());
                    resp.setTotalCount(task.getTotalCount());
                    int progress = task.getTotalCount() == 0 ? 0
                            : (int) ((double) task.getProcessedCount() / task.getTotalCount() * 100);
                    resp.setProgress(progress);
                    return Mono.just(resp);
                });
    }

    public Mono<PageResult<Object>> listTasks(Long userId, int page, int pageSize, String taskType,
                                              Integer status, String keyword, String sortBy, String sortOrder) {
        return Mono.fromCallable(() -> {
                    Sort.Direction direction = "asc".equalsIgnoreCase(sortOrder) ? Sort.Direction.ASC : Sort.Direction.DESC;
                    String sortField = sortBy == null || sortBy.isEmpty() ? "createdAt" : sortBy;
                    PageRequest pageable = PageRequest.of(Math.max(0, page - 1), Math.min(100, Math.max(1, pageSize)),
                            Sort.by(direction, sortField));
                    String typeFilter = "all".equals(taskType) ? null : taskType;
                    return taskRepository.findByFilters(userId, typeFilter, status, keyword, null, null, pageable);
                }).subscribeOn(Schedulers.boundedElastic())
                .flatMap(taskPage -> {
                    List<Mono<Object>> taskMonos = taskPage.getContent().stream()
                            .map(task -> modelService.getModelById(task.getModelId())
                                    .map(model -> {
                                        if ("single".equals(task.getTaskType())) {
                                            List<TaskDetail> details = taskDetailRepository.findByTaskId(task.getId());
                                            return toSingleEditTask(task, model,
                                                    details.isEmpty() ? null : details.get(0));
                                        } else {
                                            return toBatchListItem(task, model);
                                        }
                                    }))
                            .collect(Collectors.toList());
                    return Mono.zip(taskMonos, objects -> List.of(objects))
                            .map(list -> PageResult.of(list, page, pageSize, taskPage.getTotalElements()));
                });
    }

    public Mono<Void> deleteTask(Long userId, Long taskId) {
        return Mono.fromCallable(() -> taskRepository.findByIdAndUserId(taskId, userId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(task -> {
                    if (task == null) return Mono.error(new BusinessException(404, "任务不存在"));
                    return fileService.deleteTaskFiles(taskId)
                            .then(Mono.fromCallable(() -> {
                                transactionTemplate.execute(status -> {
                                    taskDetailRepository.deleteByTaskId(taskId);
                                    taskRepository.deleteById(taskId);
                                    return null;
                                });
                                return task;
                            }).subscribeOn(Schedulers.boundedElastic()).then());
                });
    }

    private String toFullUrl(String path) {
        if (path == null || path.isEmpty()) {
            return path;
        }
        if (path.startsWith("http://") || path.startsWith("https://")) {
            return path;
        }
        String base = appConfig.getBaseUrl();
        if (base.endsWith("/") && path.startsWith("/")) {
            return base + path.substring(1);
        }
        if (!base.endsWith("/") && !path.startsWith("/")) {
            return base + "/" + path;
        }
        return base + path;
    }

    private EditTask toSingleEditTask(Task task, Model model, TaskDetail detail) {
        EditTask et = new EditTask();
        et.setId(task.getId());
        et.setName(task.getName());
        et.setTaskType(task.getTaskType());
        et.setModel(model.getName());
        et.setStatus(convertStatus(detail != null ? detail.getStatus() : task.getStatus()));
        et.setDate(task.getCreatedAt() != null ? task.getCreatedAt().format(DATE_FORMATTER) : null);
        if (detail != null) {
            et.setImage1(toFullUrl(detail.getOptImageUrl()));
            et.setImage2(toFullUrl(detail.getSarImageUrl()));
            et.setResult(toFullUrl(detail.getResultUrl()));
            et.setResultHeatmap(toFullUrl(detail.getResultHeatmapUrl()));
        }
        return et;
    }

    private BatchEditTask toBatchEditTask(Task task, Model model, List<TaskDetail> details) {
        BatchEditTask bt = new BatchEditTask();
        bt.setId(task.getId());
        bt.setName(task.getName());
        bt.setTaskType(task.getTaskType());
        bt.setModel(model.getName());
        bt.setStatus(convertStatus(task.getStatus()));
        bt.setDate(task.getCreatedAt() != null ? task.getCreatedAt().format(DATE_FORMATTER) : null);
        bt.setCount(task.getTotalCount());
        bt.setDetails(details.stream().map(this::toBaseRecord).collect(Collectors.toList()));
        return bt;
    }

    private BatchEditTask toBatchListItem(Task task, Model model) {
        BatchEditTask bt = new BatchEditTask();
        bt.setId(task.getId());
        bt.setName(task.getName());
        bt.setTaskType(task.getTaskType());
        bt.setModel(model.getName());
        bt.setStatus(convertStatus(task.getStatus()));
        bt.setDate(task.getCreatedAt() != null ? task.getCreatedAt().format(DATE_FORMATTER) : null);
        bt.setCount(task.getTotalCount());
        bt.setDetails(null);
        return bt;
    }

    private BaseRecord toBaseRecord(TaskDetail detail) {
        BaseRecord br = new BaseRecord();
        br.setId(detail.getId());
        br.setName(detail.getName());
        br.setDate(detail.getCreatedAt() != null ? detail.getCreatedAt().format(DATE_FORMATTER) : null);
        br.setImage1(toFullUrl(detail.getOptImageUrl()));
        br.setImage2(toFullUrl(detail.getSarImageUrl()));
        br.setResult(toFullUrl(detail.getResultUrl()));
        br.setResultHeatmap(toFullUrl(detail.getResultHeatmapUrl()));
        br.setStatus(convertStatus(detail.getStatus()));
        return br;
    }

    public Mono<org.springframework.core.io.Resource> getSingleDownloadResource(Long taskId, String type) {
        return Mono.fromCallable(() -> taskRepository.findById(taskId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(task -> {
                    if (task == null) return Mono.error(new BusinessException(404, "任务不存在"));
                    List<TaskDetail> details = taskDetailRepository.findByTaskId(taskId);
                    TaskDetail detail = details.isEmpty() ? null : details.get(0);
                    if (detail == null) return Mono.error(new BusinessException(404, "任务明细不存在"));

                    if ("all".equals(type)) {
                        return fileService.createSingleResultZip(taskId, detail);
                    }

                    String path = switch (type) {
                        case "result" -> detail.getResultUrl();
                        case "heatmap" -> detail.getResultHeatmapUrl();
                        default -> null;
                    };
                    if (path == null || path.isEmpty()) {
                        return Mono.error(new BusinessException(404, "结果文件不存在"));
                    }
                    return fileService.getFile(path)
                            .flatMap(resource -> Mono.fromCallable(() -> {
                                byte[] pngBytes = FileUtil.webpToPngBytes(resource.getFile().toPath());
                                return (org.springframework.core.io.Resource)
                                        new org.springframework.core.io.ByteArrayResource(pngBytes);
                            }).subscribeOn(Schedulers.boundedElastic()));
                });
    }

    public Mono<org.springframework.core.io.Resource> getBatchDownloadResource(Long taskId) {
        return Mono.fromCallable(() -> taskRepository.findById(taskId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(task -> {
                    if (task == null) return Mono.error(new BusinessException(404, "任务不存在"));
                    if (!"batch".equals(task.getTaskType())) {
                        return Mono.error(new BusinessException(400, "不是批量任务"));
                    }
                    List<TaskDetail> details = taskDetailRepository.findByTaskId(taskId);
                    return fileService.createBatchResultZip(taskId, task.getName(), details);
                });
    }
}
