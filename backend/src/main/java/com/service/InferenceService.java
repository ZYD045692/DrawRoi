package com.service;

import com.config.AppConfig;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.SneakyThrows;
import lombok.extern.slf4j.Slf4j;
import org.springframework.core.io.FileSystemResource;
import org.springframework.http.client.MultipartBodyBuilder;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.io.BufferedInputStream;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Base64;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

@Slf4j
@Service
@RequiredArgsConstructor
public class InferenceService {

    private final AppConfig appConfig;
    private final WebClient.Builder webClientBuilder;

    public record SingleResult(byte[] maskBytes, byte[] heatmapBytes) {}
    public record BatchEntry(String name, byte[] maskBytes, byte[] heatmapBytes) {}

    private String buildPredictUrl(String endpointUrl, String modelName, String mode) {
        String base = (endpointUrl != null && !endpointUrl.isEmpty())
                ? endpointUrl : appConfig.getDefaultEndpointUrl();
        return base + "/predict/" + modelName + "/" + mode;
    }

    public Mono<SingleResult> predictSingle(Path imageA, Path imageB, String endpointUrl, String modelName) {
        String url = buildPredictUrl(endpointUrl, modelName, "single");

        MultipartBodyBuilder builder = new MultipartBodyBuilder();
        builder.part("image_a", new FileSystemResource(imageA));
        builder.part("image_b", new FileSystemResource(imageB));

        return webClientBuilder.build()
                .post()
                .uri(url)
                .bodyValue(builder.build())
                .retrieve()
                .bodyToMono(String.class)
                .map(this::parseSingleResponse)
                .doOnError(e -> log.error("单图推理失败: {}", e.getMessage()));
    }

    @SneakyThrows
    private SingleResult parseSingleResponse(String json) {
        ObjectMapper objectMapper = new ObjectMapper();
        JsonNode root = objectMapper.readTree(json);
        if (root.path("code").asInt() != 200) {
            throw new RuntimeException("模型推理错误: " + root.path("message").asText());
        }
        JsonNode data = root.path("data");
        String maskB64 = data.path("mask_base64").asText();
        String heatmapB64 = data.path("heatmap_base64").asText();
        byte[] mask = Base64.getDecoder().decode(maskB64);
        byte[] heatmap = Base64.getDecoder().decode(heatmapB64);
        return new SingleResult(mask, heatmap);
    }

    public Mono<byte[]> predictBatch(Path zipFile, String endpointUrl, String modelName) {
        String url = buildPredictUrl(endpointUrl, modelName, "batch");

        MultipartBodyBuilder builder = new MultipartBodyBuilder();
        builder.part("zip_file", new FileSystemResource(zipFile));

        return webClientBuilder.build()
                .post()
                .uri(url)
                .bodyValue(builder.build())
                .retrieve()
                .bodyToMono(byte[].class)
                .doOnError(e -> log.error("批量推理失败: {}", e.getMessage()));
    }

    public Mono<List<BatchEntry>> predictAndParseBatch(Path zipFile, String endpointUrl, String modelName) {
        return predictBatch(zipFile, endpointUrl, modelName)
                .map(this::parseBatchZip);
    }

    @SneakyThrows
    private List<BatchEntry> parseBatchZip(byte[] zipBytes) {
        List<BatchEntry> entries = new ArrayList<>();
        try (ZipInputStream zis = new ZipInputStream(new BufferedInputStream(new ByteArrayInputStream(zipBytes)))) {
            ZipEntry entry;
            while ((entry = zis.getNextEntry()) != null) {
                if (entry.isDirectory()) continue;
                String name = entry.getName();
                // entry name: "result/foo.webp" or "heatmap/foo.webp"
                int slash = name.lastIndexOf('/');
                String prefix = slash > 0 ? name.substring(0, slash) : "";
                String fileName = slash > 0 ? name.substring(slash + 1) : name;

                ByteArrayOutputStream bos = new ByteArrayOutputStream();
                zis.transferTo(bos);
                byte[] data = bos.toByteArray();
                zis.closeEntry();

                BatchEntry existing = entries.stream().filter(e -> e.name().equals(fileName)).findFirst().orElse(null);
                if (existing != null) {
                    if ("heatmap".equals(prefix)) {
                        entries.remove(existing);
                        entries.add(new BatchEntry(fileName, existing.maskBytes(), data));
                    } else {
                        entries.remove(existing);
                        entries.add(new BatchEntry(fileName, data, existing.heatmapBytes()));
                    }
                } else if ("result".equals(prefix)) {
                    entries.add(new BatchEntry(fileName, data, null));
                } else if ("heatmap".equals(prefix)) {
                    entries.add(new BatchEntry(fileName, null, data));
                }
            }
        }
        return entries;
    }
}
