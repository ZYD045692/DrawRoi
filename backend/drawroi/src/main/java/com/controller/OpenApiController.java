package com.controller;

import com.entity.Model;
import com.service.ApiKeyService;
import com.service.InferenceService;
import com.service.ModelService;
import com.utils.FileUtil;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.codec.multipart.FilePart;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.server.ServerWebExchange;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

@Slf4j
@RestController
@Tag(name = "开放 API", description = "基于 API Key 的变化检测推理接口")
@RequiredArgsConstructor
public class OpenApiController {

    private final ApiKeyService apiKeyService;
    private final ModelService modelService;
    private final InferenceService inferenceService;

    @PostMapping(value = "/drawRoi", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @Operation(summary = "变化检测推理（开放 API）", description = "自动识别单图/批量：有 zip_file 走批量，有 opt_image+sar_image 走单图")
    public Mono<?> drawRoi(
            @RequestHeader("Api-Key") String apiKey,
            @RequestPart(value = "opt_image", required = false) Mono<FilePart> optImage,
            @RequestPart(value = "sar_image", required = false) Mono<FilePart> sarImage,
            @RequestPart(value = "zip_file", required = false) Mono<FilePart> zipFile,
            @RequestPart("model") String modelName,
            ServerWebExchange exchange) {

        return apiKeyService.validateApiKey(apiKey)
                .switchIfEmpty(Mono.error(new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid API key")))
                .flatMap(key -> modelService.getModelByName(modelName)
                        .switchIfEmpty(Mono.error(new ResponseStatusException(HttpStatus.BAD_REQUEST, "未知模型: " + modelName)))
                        .flatMap(model -> zipFile.hasElement()
                                .flatMap(hasZip -> {
                                    if (hasZip) {
                                        return zipFile.flatMap(zf -> handleBatch(zf, model, exchange));
                                    }
                                    return Mono.zip(optImage, sarImage)
                                            .flatMap(tuple -> handleSingle(tuple.getT1(), tuple.getT2(), model, exchange));
                                })
                        )
                );
    }

    private Mono<Void> handleSingle(FilePart optImage, FilePart sarImage, Model model, ServerWebExchange exchange) {
        Path tempDir = Path.of(System.getProperty("java.io.tmpdir"));
        Path optTemp = tempDir.resolve("drawroi_opt_" + System.nanoTime() + ".webp");
        Path sarTemp = tempDir.resolve("drawroi_sar_" + System.nanoTime() + ".webp");

        return optImage.transferTo(optTemp)
                .then(sarImage.transferTo(sarTemp))
                .then(inferenceService.predictSingle(optTemp, sarTemp, model.getEndpointUrl(), model.getName()))
                .flatMap(result -> {
                    byte[] pngBytes = webpToPngBytes(result.maskBytes());
                    var response = exchange.getResponse();
                    response.getHeaders().setContentType(MediaType.IMAGE_PNG);
                    response.getHeaders().set(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"result.png\"");
                    response.getHeaders().setContentLength(pngBytes.length);
                    var buffer = response.bufferFactory().wrap(pngBytes);
                    return response.writeWith(Mono.just(buffer));
                })
                .onErrorMap(e -> new ResponseStatusException(HttpStatus.INTERNAL_SERVER_ERROR, "推理失败: " + e.getMessage()))
                .doFinally(sig -> {
                    silentDelete(optTemp);
                    silentDelete(sarTemp);
                });
    }

    private Mono<Void> handleBatch(FilePart zipFile, Model model, ServerWebExchange exchange) {
        return Mono.fromCallable(() -> {
            Path tempDir = Files.createTempDirectory("drawroi_batch_");
            Path zipPath = tempDir.resolve("upload.zip");
            return new Object[]{tempDir, zipPath};
        }).subscribeOn(Schedulers.boundedElastic())
                .flatMap(arr -> {
                    Path tempDir = (Path) arr[0];
                    Path zipPath = (Path) arr[1];

                    return zipFile.transferTo(zipPath)
                            .then(Mono.fromCallable(() -> {
                                // 解压
                                Path extractDir = tempDir.resolve("extract");
                                FileUtil.unzipFile(zipPath, extractDir);

                                // 找 A/B 目录
                                Path[] abDirs = findABDirs(extractDir);
                                if (abDirs[0] == null || abDirs[1] == null) {
                                    throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "ZIP 中找不到 A/ 和 B/ 目录");
                                }

                                // 收集图片对
                                List<String> names = new ArrayList<>();
                                List<Path> aFiles = new ArrayList<>();
                                List<Path> bFiles = new ArrayList<>();
                                try (var stream = Files.list(abDirs[0])) {
                                    stream.filter(Files::isRegularFile).forEach(aFile -> {
                                        String name = aFile.getFileName().toString();
                                        Path bFile = abDirs[1].resolve(name);
                                        if (Files.exists(bFile)) {
                                            names.add(name);
                                            aFiles.add(aFile);
                                            bFiles.add(bFile);
                                        }
                                    });
                                }

                                if (names.isEmpty()) {
                                    throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "A/ 和 B/ 目录中没有匹配的图像对");
                                }

                                // 按 batchSize 分批推理
                                int batchSize = model.getBatchSize() != null && model.getBatchSize() > 0 ? model.getBatchSize() : 4;
                                List<InferenceService.BatchEntry> allEntries = new ArrayList<>();

                                for (int i = 0; i < names.size(); i += batchSize) {
                                    int end = Math.min(i + batchSize, names.size());
                                    // 创建子批次 ZIP
                                    Path batchDir = tempDir.resolve("batch_" + i);
                                    Path batchA = batchDir.resolve("A");
                                    Path batchB = batchDir.resolve("B");
                                    Files.createDirectories(batchA);
                                    Files.createDirectories(batchB);

                                    for (int j = i; j < end; j++) {
                                        Files.copy(aFiles.get(j), batchA.resolve(names.get(j)));
                                        Files.copy(bFiles.get(j), batchB.resolve(names.get(j)));
                                    }

                                    Path batchZip = tempDir.resolve("batch_" + i + ".zip");
                                    FileUtil.createZip(batchDir, batchZip).block();

                                    List<InferenceService.BatchEntry> entries = inferenceService
                                            .predictAndParseBatch(batchZip, model.getEndpointUrl(), model.getName())
                                            .block();

                                    if (entries != null) {
                                        allEntries.addAll(entries);
                                    }

                                    // 清理子批次临时文件
                                    silentDelete(batchZip);
                                    FileUtil.deleteDirectory(batchDir);
                                }

                                // 打包最终结果 ZIP
                                ByteArrayOutputStream zipBaos = new ByteArrayOutputStream();
                                try (ZipOutputStream zos = new ZipOutputStream(zipBaos)) {
                                    for (InferenceService.BatchEntry entry : allEntries) {
                                        String baseName = entry.name();
                                        int dot = baseName.lastIndexOf('.');
                                        String pngName = (dot > 0 ? baseName.substring(0, dot) : baseName) + ".png";

                                        if (entry.maskBytes() != null) {
                                            zos.putNextEntry(new ZipEntry("result/" + pngName));
                                            zos.write(webpToPngBytes(entry.maskBytes()));
                                            zos.closeEntry();
                                        }
                                        if (entry.heatmapBytes() != null) {
                                            zos.putNextEntry(new ZipEntry("heatmap/" + pngName));
                                            zos.write(webpToPngBytes(entry.heatmapBytes()));
                                            zos.closeEntry();
                                        }
                                    }
                                }

                                // 清理临时目录
                                FileUtil.deleteDirectory(tempDir);

                                return zipBaos.toByteArray();
                            }).subscribeOn(Schedulers.boundedElastic())
                            .flatMap(zipBytes -> {
                                var response = exchange.getResponse();
                                response.getHeaders().setContentType(MediaType.APPLICATION_OCTET_STREAM);
                                response.getHeaders().set(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"result.zip\"");
                                response.getHeaders().setContentLength(zipBytes.length);
                                var buffer = response.bufferFactory().wrap(zipBytes);
                                return response.writeWith(Mono.just(buffer));
                            })
                    );
                });
    }

    private Path[] findABDirs(Path root) {
        Path aDir = root.resolve("A");
        Path bDir = root.resolve("B");
        if (Files.exists(aDir) && Files.exists(bDir)) {
            return new Path[]{aDir, bDir};
        }
        try (var stream = Files.list(root)) {
            for (Path sub : stream.filter(Files::isDirectory).toList()) {
                Path[] found = findABDirs(sub);
                if (found[0] != null) return found;
            }
        } catch (IOException ignored) {}
        return new Path[]{null, null};
    }

    private byte[] webpToPngBytes(byte[] webpBytes) {
        try {
            BufferedImage image = ImageIO.read(new ByteArrayInputStream(webpBytes));
            if (image == null) throw new IOException("无法读取 WebP 图片");
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            ImageIO.write(image, "png", out);
            return out.toByteArray();
        } catch (IOException e) {
            throw new ResponseStatusException(HttpStatus.INTERNAL_SERVER_ERROR, "图片转换失败: " + e.getMessage());
        }
    }

    private void silentDelete(Path path) {
        try { Files.deleteIfExists(path); } catch (IOException ignored) {}
    }
}
