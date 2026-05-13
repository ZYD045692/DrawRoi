package com.service;

import com.config.AppConfig;
import com.dao.TaskDetailRepository;
import com.entity.TaskDetail;
import com.utils.FileUtil;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.core.io.FileSystemResource;
import org.springframework.core.io.Resource;
import org.springframework.http.codec.multipart.FilePart;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.Stream;

@Service
@RequiredArgsConstructor
public class FileService {

    private final AppConfig appConfig;
    private final TaskDetailRepository taskDetailRepository;

    public Path getUploadBasePath() {
        return Paths.get(appConfig.getUploadPath()).toAbsolutePath().normalize();
    }

    public Path getPicturesBasePath() {
        return Paths.get(appConfig.getPicturesPath()).toAbsolutePath().normalize();
    }

    public Path getTempBasePath() {
        return Paths.get(appConfig.getTempPath()).toAbsolutePath().normalize();
    }

    public Path getBatchBasePath() {
        return Paths.get(appConfig.getBatchPath()).toAbsolutePath().normalize();
    }

    // ===== 单图：保存上传图片为 webp（平铺存储） =====
    public Mono<String> saveTaskImageAsWebp(FilePart filePart, Long taskId, String type, Long userId) {
        Path dir = getPicturesBasePath().resolve(type);
        String randomWebpName = randomWebpName(userId, taskId);
        Path target = dir.resolve(randomWebpName);
        return FileUtil.ensureDirectory(dir)
                .then(Mono.fromCallable(() -> Files.createTempFile("drawroi_", "_" + filePart.filename()))
                        .subscribeOn(Schedulers.boundedElastic()))
                .flatMap(tempFile ->
                        filePart.transferTo(tempFile)
                                .then(Mono.fromCallable(() -> {
                                    FileUtil.convertToWebp(tempFile, target);
                                    Files.deleteIfExists(tempFile);
                                    return target;
                                }).subscribeOn(Schedulers.boundedElastic()))
                )
                .map(path -> "/pictures/" + type + "/" + randomWebpName);
    }

    // ===== 批量：将解压后的 A/B 图片转为 webp（平铺存储） =====
    public Mono<List<BatchImageInfo>> convertBatchImagesToWebp(Long taskId, Path extractDir, Long userId) {
        return Mono.fromCallable(() -> {
            Path[] dirs = findABDirs(extractDir);
            Path aDir = dirs[0];
            Path bDir = dirs[1];
            Path targetADir = getPicturesBasePath().resolve("opt");
            Path targetBDir = getPicturesBasePath().resolve("sar");
            FileUtil.ensureDirectory(targetADir).block();
            FileUtil.ensureDirectory(targetBDir).block();

            List<BatchImageInfo> result = new ArrayList<>();

            if (aDir != null && bDir != null && Files.exists(aDir) && Files.exists(bDir)) {
                try (Stream<Path> stream = Files.list(aDir)) {
                    List<Path> aFiles = stream.filter(Files::isRegularFile).collect(Collectors.toList());
                    for (Path aFile : aFiles) {
                        String originalName = aFile.getFileName().toString();
                        Path bFile = bDir.resolve(originalName);

                        if (Files.exists(bFile)) {
                            String randomWebpName = randomWebpName(userId, taskId);
                            Path targetA = targetADir.resolve(randomWebpName);
                            Path targetB = targetBDir.resolve(randomWebpName);
                            FileUtil.convertToWebp(aFile, targetA);
                            FileUtil.convertToWebp(bFile, targetB);
                            result.add(new BatchImageInfo(originalName, randomWebpName));
                        }
                    }
                }
            }

            // 转换完成，删除解压目录
            FileUtil.deleteDirectory(extractDir);
            return result;
        }).subscribeOn(Schedulers.boundedElastic());
    }

    private Path[] findABDirs(Path root) {
        Path aDir = root.resolve("A");
        Path bDir = root.resolve("B");
        if (Files.exists(aDir) && Files.exists(bDir)) {
            return new Path[]{aDir, bDir};
        }
        try (Stream<Path> stream = Files.list(root)) {
            List<Path> subDirs = stream.filter(Files::isDirectory).collect(Collectors.toList());
            for (Path sub : subDirs) {
                Path subA = sub.resolve("A");
                Path subB = sub.resolve("B");
                if (Files.exists(subA) && Files.exists(subB)) {
                    return new Path[]{subA, subB};
                }
            }
        } catch (IOException e) {
            // ignore
        }
        return new Path[]{null, null};
    }

    public record BatchImageInfo(String originalName, String webpName) {}

    // ===== 生成假结果：将上传的图复制为结果 =====
    public Mono<Void> generateFakeResults(Long taskId, String taskType, List<TaskDetail> details) {
        return Mono.fromRunnable(() -> {
            try {
                Path resultDir = getPicturesBasePath().resolve("result");
                Path heatmapDir = getPicturesBasePath().resolve("heatmap");
                Files.createDirectories(resultDir);
                Files.createDirectories(heatmapDir);

                for (TaskDetail detail : details) {
                    String optUrl = detail.getOptImageUrl();
                    String sarUrl = detail.getSarImageUrl();
                    if (optUrl == null || sarUrl == null) continue;

                    String webpName = toWebpName(detail.getName());
                    if (!webpName.endsWith(".webp")) {
                        webpName = webpName + ".webp";
                    }

                    Path srcResult = resolvePath(optUrl);
                    Path srcHeatmap = resolvePath(sarUrl);
                    Path dstResult = resultDir.resolve(webpName);
                    Path dstHeatmap = heatmapDir.resolve(webpName);

                    if (Files.exists(srcResult)) {
                        Files.copy(srcResult, dstResult, StandardCopyOption.REPLACE_EXISTING);
                    }
                    if (Files.exists(srcHeatmap)) {
                        Files.copy(srcHeatmap, dstHeatmap, StandardCopyOption.REPLACE_EXISTING);
                    }
                }
            } catch (Exception e) {
                // ignore fake result generation errors
            }
        }).subscribeOn(Schedulers.boundedElastic()).then();
    }

    // ===== 获取文件 =====
    public Mono<Resource> getFile(String relativePath) {
        return Mono.fromCallable(() -> {
            Path path;
            if (relativePath.startsWith("/pictures/")) {
                String cleanPath = relativePath.substring("/pictures/".length());
                path = getPicturesBasePath().resolve(cleanPath).normalize();
                if (!path.startsWith(getPicturesBasePath())) {
                    throw new SecurityException("非法路径");
                }
            } else if (relativePath.startsWith("/uploads/")) {
                String cleanPath = relativePath.replace("/uploads/", "");
                path = getUploadBasePath().resolve(cleanPath).normalize();
                if (!path.startsWith(getUploadBasePath())) {
                    throw new SecurityException("非法路径");
                }
            } else {
                throw new SecurityException("非法路径前缀");
            }
            return (Resource) new FileSystemResource(path);
        }).subscribeOn(Schedulers.boundedElastic());
    }

    // ===== 批量结果 ZIP（写入系统临时目录，返回自动清理的 Resource） =====
    public Mono<Resource> createBatchResultZip(Long taskId, String taskName, List<TaskDetail> details) {
        return Mono.fromCallable(() -> {
            Path tempDir = Files.createTempDirectory("batch_result_" + taskId + "_");
            Path optDir = tempDir.resolve("opt");
            Path sarDir = tempDir.resolve("sar");
            Path resultDir = tempDir.resolve("result");
            Path heatmapDir = tempDir.resolve("resultHeatmap");
            Files.createDirectories(optDir);
            Files.createDirectories(sarDir);
            Files.createDirectories(resultDir);
            Files.createDirectories(heatmapDir);

            for (TaskDetail detail : details) {
                String pngName = toPngName(detail.getName());
                copyIfExists(detail.getOptImageUrl(), optDir.resolve(pngName));
                copyIfExists(detail.getSarImageUrl(), sarDir.resolve(pngName));

                if (detail.getResultUrl() != null) {
                    Path src = resolvePath(detail.getResultUrl());
                    if (Files.exists(src)) {
                        Files.write(resultDir.resolve(pngName), FileUtil.webpToPngBytes(src));
                    }
                }
                if (detail.getResultHeatmapUrl() != null) {
                    Path src = resolvePath(detail.getResultHeatmapUrl());
                    if (Files.exists(src)) {
                        String hmName = pngName;
                        int dot = hmName.lastIndexOf('.');
                        if (dot > 0) {
                            hmName = hmName.substring(0, dot) + "_heatmap" + hmName.substring(dot);
                        } else {
                            hmName = hmName + "_heatmap";
                        }
                        Files.write(heatmapDir.resolve(hmName), FileUtil.webpToPngBytes(src));
                    }
                }
            }

            Path zipFile = tempDir.getParent().resolve(taskName + ".zip");
            FileUtil.createZip(tempDir, zipFile).block();
            return (Resource) new DeleteOnCloseResource(zipFile, tempDir);
        }).subscribeOn(Schedulers.boundedElastic());
    }

    // ===== 标记结果 ZIP（写入系统临时目录，返回自动清理的 Resource） =====
    public Mono<Resource> createMarkedResultsZip(List<TaskDetail> details, Map<Long, String> taskNames) {
        return Mono.fromCallable(() -> {
            Path tempDir = Files.createTempDirectory("marked_");
            Path optDir = tempDir.resolve("opt");
            Path sarDir = tempDir.resolve("sar");
            Path resultDir = tempDir.resolve("result");
            Path heatmapDir = tempDir.resolve("resultHeatmap");
            Files.createDirectories(optDir);
            Files.createDirectories(sarDir);
            Files.createDirectories(resultDir);
            Files.createDirectories(heatmapDir);

            for (TaskDetail detail : details) {
                String taskName = taskNames.getOrDefault(detail.getTaskId(), String.valueOf(detail.getTaskId()));
                String baseName = taskName + "_" + detail.getTaskId() + "_" + detail.getName();
                String name = toPngName(baseName);
                copyIfExists(detail.getOptImageUrl(), optDir.resolve(name));
                copyIfExists(detail.getSarImageUrl(), sarDir.resolve(name));

                if (detail.getResultUrl() != null) {
                    Path src = resolvePath(detail.getResultUrl());
                    if (Files.exists(src)) {
                        Files.write(resultDir.resolve(name), FileUtil.webpToPngBytes(src));
                    }
                }
                if (detail.getResultHeatmapUrl() != null) {
                    Path src = resolvePath(detail.getResultHeatmapUrl());
                    if (Files.exists(src)) {
                        String hmName = name;
                        int dot = hmName.lastIndexOf('.');
                        if (dot > 0) {
                            hmName = hmName.substring(0, dot) + "_heatmap" + hmName.substring(dot);
                        } else {
                            hmName = hmName + "_heatmap";
                        }
                        Files.write(heatmapDir.resolve(hmName), FileUtil.webpToPngBytes(src));
                    }
                }
            }

            Path zipFile = tempDir.getParent().resolve("marked_results_" + System.currentTimeMillis() + ".zip");
            FileUtil.createZip(tempDir, zipFile).block();
            return (Resource) new DeleteOnCloseResource(zipFile, tempDir);
        }).subscribeOn(Schedulers.boundedElastic());
    }

    // ===== 自动清理的 Resource：流关闭后删除 zip 和临时目录 =====
    public static class DeleteOnCloseResource extends FileSystemResource {
        private final Path tempDir;

        public DeleteOnCloseResource(Path zipFile, Path tempDir) {
            super(zipFile);
            this.tempDir = tempDir;
        }

        @Override
        public InputStream getInputStream() throws IOException {
            InputStream delegate = super.getInputStream();
            return new FilterInputStream(delegate) {
                private boolean closed = false;
                @Override
                public void close() throws IOException {
                    if (!closed) {
                        closed = true;
                        try {
                            super.close();
                        } finally {
                            FileUtil.deleteDirectory(tempDir);
                            try { Files.deleteIfExists(getFile().toPath()); } catch (IOException ignored) { }
                        }
                    }
                }
            };
        }
    }

    private void copyIfExists(String url, Path dst) throws IOException {
        if (url == null) return;
        Path src = resolvePath(url);
        if (Files.exists(src)) {
            Files.copy(src, dst, StandardCopyOption.REPLACE_EXISTING);
        }
    }

    // ===== 单任务结果打包 ZIP =====
    public Mono<Resource> createSingleResultZip(Long taskId, TaskDetail detail) {
        return Mono.fromCallable(() -> {
            Path tempDir = Files.createTempDirectory("single_result_" + taskId + "_");
            copyIfExists(detail.getOptImageUrl(), tempDir.resolve("opt.webp"));
            copyIfExists(detail.getSarImageUrl(), tempDir.resolve("sar.webp"));
            copyIfExists(detail.getResultUrl(), tempDir.resolve("result.webp"));
            copyIfExists(detail.getResultHeatmapUrl(), tempDir.resolve("heatmap.webp"));
            Path zipFile = tempDir.getParent().resolve(taskId + "_result.zip");
            FileUtil.createZip(tempDir, zipFile).block();
            return (Resource) new DeleteOnCloseResource(zipFile, tempDir);
        }).subscribeOn(Schedulers.boundedElastic());
    }

    // ===== 删除任务文件（逐文件删除） =====
    public Mono<Void> deleteTaskFiles(Long taskId) {
        return Mono.fromRunnable(() -> {
            try {
                // 删除 uploads/temp/{taskId}/
                Path batchDir = getBatchBasePath().resolve(String.valueOf(taskId));
                FileUtil.deleteDirectory(batchDir);

                // 从数据库查出所有文件路径，逐个删除
                List<TaskDetail> details = taskDetailRepository.findByTaskId(taskId);
                for (TaskDetail detail : details) {
                    deleteFileIfExists(detail.getOptImageUrl());
                    deleteFileIfExists(detail.getSarImageUrl());
                    deleteFileIfExists(detail.getResultUrl());
                    deleteFileIfExists(detail.getResultHeatmapUrl());
                }
            } catch (Exception e) {
                // ignore cleanup errors
            }
        }).subscribeOn(Schedulers.boundedElastic()).then();
    }

    private void deleteFileIfExists(String url) {
        if (url == null || url.isEmpty()) return;
        try {
            Path path = resolvePath(url);
            Files.deleteIfExists(path);
        } catch (Exception ignored) {}
    }

    private Path resolvePath(String relativePath) {
        if (relativePath.startsWith("/pictures/")) {
            String cleanPath = relativePath.substring("/pictures/".length());
            return getPicturesBasePath().resolve(cleanPath).normalize();
        }
        String cleanPath = relativePath.replace("/uploads/", "");
        return getUploadBasePath().resolve(cleanPath).normalize();
    }

    private String randomWebpName(Long userId, Long taskId) {
        return userId + "_" + taskId + "_" + java.util.UUID.randomUUID().toString().replace("-", "") + ".webp";
    }

    private String toPngName(String originalFilename) {
        if (originalFilename == null) return "image.png";
        String base = originalFilename;
        int dot = base.lastIndexOf('.');
        if (dot > 0) {
            base = base.substring(0, dot);
        }
        return base + ".png";
    }

    private String toWebpName(String originalFilename) {
        if (originalFilename == null) return "image.webp";
        String base = originalFilename;
        int dot = base.lastIndexOf('.');
        if (dot > 0) {
            base = base.substring(0, dot);
        }
        return base + ".webp";
    }
}
