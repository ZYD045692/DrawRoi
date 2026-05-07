# 推理测试报告

> 测试时间: 2026-05-02  
> 模型: BIT  
> 设备: CUDA  

---

## 1. 单图推理

| 项目 | 结果 |
|------|------|
| 端点 | `POST /predict/BIT/single` |
| 请求 | `image_a` + `image_b` (PNG) |
| HTTP 状态 | 200 |
| 耗时 | 7.44s（含首次加载权重） |
| 输出形状 | [256, 256] |
| 变化比例 | 18.62% |
| mask_base64 | 1660 字节 |
| heatmap_base64 | 33444 字节 |
| 卸载 | 推理后模型已从 GPU 移除 |

---

## 2. 批量推理

| 项目 | 结果 |
|------|------|
| 端点 | `POST /predict/BIT/batch` |
| 请求 | `zip_file` = `data (2).zip` (4 对图片) |
| HTTP 状态 | 200 |
| 耗时 | 0.67s（模型已缓存） |
| 返回 ZIP 大小 | 63556 字节 |

ZIP 内容:

```
heatmap/1.png   (25059B)
heatmap/2.png   (12876B)
heatmap/3.png   (11194B)
heatmap/4.png   (11606B)
result/1.png    (1245B)
result/2.png    (610B)
result/3.png    (584B)
result/4.png    (762B)
```

- 掩码 4 张，热力图 4 张，一一对应
- 按 val_batch_size 分块 GPU forward
- 推理后模型从 GPU 卸载

---

## 3. 总结

| 测试项 | 结果 |
|--------|------|
| 单图推理 | 通过 |
| 批量推理 | 通过 |
| GPU 卸载 | 推理完成后自动清显存 |
| mask 输出 | 正常 |
| heatmap 输出 | 正常（批量 ZIP 含 heatmap/ 目录） |
