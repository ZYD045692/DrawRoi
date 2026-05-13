package com.utils;

import org.apache.commons.io.IOUtils;
import org.springframework.http.codec.multipart.FilePart;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import javax.imageio.ImageIO;
import javax.imageio.ImageWriteParam;
import javax.imageio.ImageWriter;
import javax.imageio.stream.ImageOutputStream;
import java.awt.image.BufferedImage;
import java.awt.image.ColorModel;
import java.awt.image.WritableRaster;
import java.io.*;
import java.nio.file.*;
import java.util.UUID;
import java.util.zip.*;

public class FileUtil {

    public static String generateFilename(String originalFilename) {
        String ext = "";
        if (originalFilename != null && originalFilename.contains(".")) {
            ext = originalFilename.substring(originalFilename.lastIndexOf("."));
        }
        return UUID.randomUUID().toString().replace("-", "") + ext;
    }

    public static Mono<Path> saveFilePart(FilePart filePart, Path directory) {
        String filename = generateFilename(filePart.filename());
        Path target = directory.resolve(filename);
        return filePart.transferTo(target)
                .then(Mono.fromCallable(() -> target));
    }

    public static Mono<Void> ensureDirectory(Path path) {
        return Mono.fromRunnable(() -> {
            try {
                Files.createDirectories(path);
            } catch (IOException e) {
                throw new RuntimeException("Failed to create directory: " + path, e);
            }
        }).subscribeOn(Schedulers.boundedElastic()).then();
    }

    public static void unzipFile(Path zipFile, Path targetDir) throws IOException {
        Files.createDirectories(targetDir);
        try (ZipInputStream zis = new ZipInputStream(new BufferedInputStream(Files.newInputStream(zipFile)))) {
            ZipEntry entry;
            while ((entry = zis.getNextEntry()) != null) {
                Path entryPath = targetDir.resolve(entry.getName());
                if (entry.isDirectory()) {
                    Files.createDirectories(entryPath);
                } else {
                    Files.createDirectories(entryPath.getParent());
                    try (OutputStream out = new BufferedOutputStream(Files.newOutputStream(entryPath))) {
                        IOUtils.copy(zis, out);
                    }
                }
                zis.closeEntry();
            }
        }
    }

    public static Mono<Path> unzip(FilePart zipFilePart, Path targetDir) {
        return Mono.fromCallable(() -> Files.createTempFile("upload_", ".zip"))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(tempZip ->
                    zipFilePart.transferTo(tempZip)
                        .then(Mono.fromCallable(() -> {
                            try (ZipInputStream zis = new ZipInputStream(new BufferedInputStream(Files.newInputStream(tempZip)))) {
                                ZipEntry entry;
                                while ((entry = zis.getNextEntry()) != null) {
                                    Path entryPath = targetDir.resolve(entry.getName());
                                    if (entry.isDirectory()) {
                                        Files.createDirectories(entryPath);
                                    } else {
                                        Files.createDirectories(entryPath.getParent());
                                        try (OutputStream out = new BufferedOutputStream(Files.newOutputStream(entryPath))) {
                                            IOUtils.copy(zis, out);
                                        }
                                    }
                                    zis.closeEntry();
                                }
                            } finally {
                                Files.deleteIfExists(tempZip);
                            }
                            return targetDir;
                        }).subscribeOn(Schedulers.boundedElastic()))
                );
    }

    public static Mono<Path> createZip(Path sourceDir, Path zipFile) {
        return Mono.fromCallable(() -> {
            Files.createDirectories(zipFile.getParent());
            try (ZipOutputStream zos = new ZipOutputStream(new BufferedOutputStream(Files.newOutputStream(zipFile)))) {
                Files.walk(sourceDir).forEach(path -> {
                    if (Files.isDirectory(path)) return;
                    String zipEntryName = sourceDir.relativize(path).toString().replace("\\", "/");
                    try {
                        zos.putNextEntry(new ZipEntry(zipEntryName));
                        Files.copy(path, zos);
                        zos.closeEntry();
                    } catch (IOException e) {
                        throw new RuntimeException(e);
                    }
                });
            }
            return zipFile;
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public static void deleteDirectory(Path path) throws IOException {
        if (!Files.exists(path)) return;
        Files.walk(path)
                .sorted((a, b) -> -a.compareTo(b))
                .forEach(p -> {
                    try {
                        Files.deleteIfExists(p);
                    } catch (IOException e) {
                        // ignore
                    }
                });
    }

    public static void convertToWebp(Path source, Path target) throws IOException {
        BufferedImage image = ImageIO.read(source.toFile());
        if (image == null) {
            throw new IOException("无法读取图片: " + source);
        }
        Files.createDirectories(target.getParent());
        // 转为 RGB 兼容格式，避免 alpha 通道导致 WebP 编码异常
        BufferedImage rgb = toRgbImage(image);
        ImageWriter writer = ImageIO.getImageWritersByMIMEType("image/webp").next();
        ImageWriteParam param = writer.getDefaultWriteParam();
        param.setCompressionMode(ImageWriteParam.MODE_EXPLICIT);
        param.setCompressionType("Lossy");
        param.setCompressionQuality(0.9f);
        try (ImageOutputStream ios = ImageIO.createImageOutputStream(Files.newOutputStream(target))) {
            writer.setOutput(ios);
            writer.write(null, new javax.imageio.IIOImage(rgb, null, null), param);
        } finally {
            writer.dispose();
        }
    }

    private static BufferedImage toRgbImage(BufferedImage src) {
        if (src.getType() == BufferedImage.TYPE_3BYTE_BGR) return src;
        ColorModel cm = src.getColorModel();
        if (!cm.hasAlpha()) {
            return new BufferedImage(src.getWidth(), src.getHeight(), BufferedImage.TYPE_3BYTE_BGR);
        }
        BufferedImage dest = new BufferedImage(src.getWidth(), src.getHeight(), BufferedImage.TYPE_INT_RGB);
        dest.getGraphics().drawImage(src, 0, 0, null);
        return dest;
    }

    public static byte[] webpToPngBytes(Path webpFile) throws IOException {
        BufferedImage image = ImageIO.read(webpFile.toFile());
        if (image == null) {
            throw new IOException("无法读取 WebP 图片: " + webpFile);
        }
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ImageIO.write(image, "png", out);
        return out.toByteArray();
    }
}
