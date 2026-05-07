package com.config;

import lombok.Data;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.event.EventListener;
import org.springframework.web.reactive.function.client.WebClient;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

@Slf4j
@Data
@Configuration
@ConfigurationProperties(prefix = "app")
public class AppConfig {
    private String uploadPath = "uploads";
    private String picturesPath = "pictures";
    private String tempPath = "uploads/temp";
    private String batchPath = "uploads/batch";
    private long maxFileSize = 20 * 1024 * 1024L;
    private long maxBatchZipSize = 500 * 1024 * 1024L;
    private long maxAvatarSize = 5 * 1024 * 1024L;
    private String baseUrl = "http://localhost:8080";
    private String defaultEndpointUrl = "http://localhost:5000";

    @EventListener(ApplicationReadyEvent.class)
    public void init() {
        String[] dirs = {
            uploadPath,
            picturesPath,
            picturesPath + "/opt",
            picturesPath + "/sar",
            picturesPath + "/result",
            picturesPath + "/heatmap",
            tempPath,
            batchPath
        };
        StringBuilder sb = new StringBuilder("目录初始化完成:\n");
        for (String dir : dirs) {
            Path path = Paths.get(dir).toAbsolutePath().normalize();
            try {
                Files.createDirectories(path);
                sb.append("  ✓ ").append(path).append("\n");
            } catch (Exception e) {
                sb.append("  ✗ ").append(path).append(" - ").append(e.getMessage()).append("\n");
            }
        }
        log.info(sb.toString().trim());
    }

    @Bean
    public WebClient.Builder webClientBuilder() {
        return WebClient.builder();
    }
}
