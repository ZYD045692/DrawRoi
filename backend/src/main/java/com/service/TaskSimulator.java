package com.service;

import com.dao.TaskDetailRepository;
import com.dao.TaskRepository;
import com.entity.Model;
import com.entity.Task;
import com.entity.TaskDetail;
import com.entity.vo.TaskStatusResponse;
import com.utils.FileUtil;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.util.List;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Slf4j
@Service
@RequiredArgsConstructor
public class TaskSimulator {

    private final TaskRepository taskRepository;
    private final TaskDetailRepository taskDetailRepository;
    private final TaskProgressPublisher publisher;
    private final FileService fileService;
    private final InferenceService inferenceService;
    private final TransactionTemplate transactionTemplate;
    private final ScheduledExecutorService executor = Executors.newScheduledThreadPool(2);

    public void startSimulation(Long taskId, Model model) {
        Mono.fromCallable(() -> {
            Task task = taskRepository.findById(taskId).orElse(null);
            if (task == null) return false;

            List<TaskDetail> details = taskDetailRepository.findByTaskId(taskId);
            if (details.isEmpty()) return false;

            transactionTemplate.execute(status -> {
                task.setStatus(1);
                taskRepository.save(task);
                return null;
            });

            if ("batch".equals(task.getTaskType())) {
                startBatchSimulation(task, model, details);
            } else {
                startSingleSimulation(task, model, details);
            }
            return true;
        }).subscribeOn(Schedulers.boundedElastic()).subscribe();
    }

    private void startSingleSimulation(Task task, Model model, List<TaskDetail> details) {
        Long taskId = task.getId();
        AtomicInteger processed = new AtomicInteger(0);
        int total = details.size();

        for (int i = 0; i < total; i++) {
            final int index = i;
            executor.schedule(() -> {
                try {
                    TaskDetail detail = details.get(index);

                    Path picturesBase = fileService.getPicturesBasePath();
                    Path resultDir = picturesBase.resolve("result");
                    Path heatmapDir = picturesBase.resolve("heatmap");
                    Files.createDirectories(resultDir);
                    Files.createDirectories(heatmapDir);

                    String optRelative = detail.getOptImageUrl().replace("/pictures/", "");
                    String sarRelative = detail.getSarImageUrl().replace("/pictures/", "");
                    Path imageA = picturesBase.resolve(optRelative).normalize();
                    Path imageB = picturesBase.resolve(sarRelative).normalize();

                    InferenceService.SingleResult result = inferenceService.predictSingle(
                            imageA, imageB, model.getEndpointUrl(), model.getName()).block();

                    String rawName = detail.getName();
                    int dot = rawName.lastIndexOf('.');
                    String resultName = (dot > 0) ? rawName.substring(0, dot) + ".webp" : rawName + ".webp";

                    Files.write(resultDir.resolve(resultName), result.maskBytes());
                    Files.write(heatmapDir.resolve(resultName), result.heatmapBytes());

                    int current = transactionTemplate.execute(status -> {
                        detail.setStatus(2);
                        detail.setResultUrl("/pictures/result/" + resultName);
                        detail.setResultHeatmapUrl("/pictures/heatmap/" + resultName);
                        detail.setCompletedAt(LocalDateTime.now());
                        taskDetailRepository.save(detail);

                        int c = processed.incrementAndGet();
                        task.setProcessedCount(c);
                        if (c >= total) {
                            task.setStatus(2);
                            task.setCompletedAt(LocalDateTime.now());
                        }
                        taskRepository.save(task);
                        return c;
                    });

                    TaskStatusResponse resp = new TaskStatusResponse();
                    resp.setId(taskId);
                    resp.setStatus(current >= total ? 2 : 1);
                    resp.setProcessedCount(current);
                    resp.setTotalCount(total);
                    resp.setProgress((int) ((double) current / total * 100));
                    publisher.publish(taskId, resp);
                } catch (Exception e) {
                    log.error("单图推理失败: taskId={}, detail={}", taskId, details.get(index).getName(), e);
                    failDetail(task, details.get(index), processed, total);
                }
            }, (index + 1) * 2L, TimeUnit.SECONDS);
        }
    }

    private void startBatchSimulation(Task task, Model model, List<TaskDetail> details) {
        Long taskId = task.getId();
        int batchSize = model.getBatchSize() != null && model.getBatchSize() > 0 ? model.getBatchSize() : 4;
        int total = details.size();
        int numBatches = (int) Math.ceil((double) total / batchSize);
        AtomicInteger processed = new AtomicInteger(0);

        Path picturesBase = fileService.getPicturesBasePath();

        for (int batchIdx = 0; batchIdx < numBatches; batchIdx++) {
            final int bIdx = batchIdx;
            executor.schedule(() -> {
                Path tempDir = null;
                Path zipPath = null;
                try {
                    int start = bIdx * batchSize;
                    int end = Math.min(start + batchSize, total);
                    List<TaskDetail> batch = details.subList(start, end);

                    // Create temp directory with A/ and B/ subdirs
                    tempDir = Files.createTempDirectory("batch_" + taskId + "_" + bIdx + "_");
                    Path aDir = tempDir.resolve("A");
                    Path bDir = tempDir.resolve("B");
                    Files.createDirectories(aDir);
                    Files.createDirectories(bDir);

                    // Copy files into A/ and B/ with original names
                    for (TaskDetail detail : batch) {
                        String optRelative = detail.getOptImageUrl().replace("/pictures/", "");
                        String sarRelative = detail.getSarImageUrl().replace("/pictures/", "");
                        Path optSrc = picturesBase.resolve(optRelative).normalize();
                        Path sarSrc = picturesBase.resolve(sarRelative).normalize();
                        Files.copy(optSrc, aDir.resolve(detail.getName()));
                        Files.copy(sarSrc, bDir.resolve(detail.getName()));
                    }

                    // Create ZIP and send to Flask
                    zipPath = tempDir.getParent().resolve("batch_" + taskId + "_" + bIdx + ".zip");
                    zipPath = FileUtil.createZip(tempDir, zipPath).block();

                    List<InferenceService.BatchEntry> entries = inferenceService
                            .predictAndParseBatch(zipPath, model.getEndpointUrl(), model.getName())
                            .block();

                    // Write results to flat directories
                    Path resultDir = picturesBase.resolve("result");
                    Path heatmapDir = picturesBase.resolve("heatmap");
                    Files.createDirectories(resultDir);
                    Files.createDirectories(heatmapDir);

                    for (TaskDetail detail : batch) {
                        String rawName = detail.getName();
                        int dot = rawName.lastIndexOf('.');
                        String resultName = (dot > 0) ? rawName.substring(0, dot) + ".webp" : rawName + ".webp";

                        InferenceService.BatchEntry entry = entries != null ? entries.stream()
                                .filter(e -> e.name().equals(resultName))
                                .findFirst().orElse(null) : null;

                        if (entry != null && entry.maskBytes() != null && entry.heatmapBytes() != null) {
                            Files.write(resultDir.resolve(resultName), entry.maskBytes());
                            Files.write(heatmapDir.resolve(resultName), entry.heatmapBytes());

                            transactionTemplate.execute(status -> {
                                detail.setStatus(2);
                                detail.setResultUrl("/pictures/result/" + resultName);
                                detail.setResultHeatmapUrl("/pictures/heatmap/" + resultName);
                                detail.setCompletedAt(LocalDateTime.now());
                                taskDetailRepository.save(detail);
                                return null;
                            });
                        } else {
                            transactionTemplate.execute(status -> {
                                detail.setStatus(3);
                                detail.setErrorMessage("批次推理未返回结果");
                                taskDetailRepository.save(detail);
                                return null;
                            });
                        }
                    }

                    int current = transactionTemplate.execute(status -> {
                        int c = processed.addAndGet(batch.size());
                        task.setProcessedCount(c);
                        if (c >= total) {
                            task.setStatus(2);
                            task.setCompletedAt(LocalDateTime.now());
                        }
                        taskRepository.save(task);
                        return c;
                    });

                    TaskStatusResponse resp = new TaskStatusResponse();
                    resp.setId(taskId);
                    resp.setStatus(current >= total ? 2 : 1);
                    resp.setProcessedCount(current);
                    resp.setTotalCount(total);
                    resp.setProgress((int) ((double) current / total * 100));
                    publisher.publish(taskId, resp);

                } catch (Exception e) {
                    log.error("批量推理失败: taskId={}, batchIdx={}", taskId, bIdx, e);
                    int start = bIdx * batchSize;
                    int end = Math.min(start + batchSize, total);
                    for (int j = start; j < end; j++) {
                        failDetail(task, details.get(j), processed, total);
                    }
                } finally {
                    if (zipPath != null) {
                        try { Files.deleteIfExists(zipPath); } catch (Exception ignored) {}
                    }
                    if (tempDir != null) {
                        try { FileUtil.deleteDirectory(tempDir); } catch (Exception ignored) {}
                    }
                }
            }, (bIdx + 1) * 2L, TimeUnit.SECONDS);
        }
    }

    private void failDetail(Task task, TaskDetail detail, AtomicInteger processed, int total) {
        transactionTemplate.execute(status -> {
            detail.setStatus(3);
            taskDetailRepository.save(detail);

            int c = processed.incrementAndGet();
            task.setProcessedCount(c);
            if (c >= total) {
                task.setStatus(3);
            }
            taskRepository.save(task);
            return null;
        });

        TaskStatusResponse resp = new TaskStatusResponse();
        resp.setId(task.getId());
        resp.setStatus(3);
        resp.setProcessedCount(processed.get());
        resp.setTotalCount(total);
        resp.setProgress((int) ((double) processed.get() / total * 100));
        publisher.publish(task.getId(), resp);
    }
}
