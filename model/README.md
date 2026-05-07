# model — PyTorch 推理与训练服务

基于 PyTorch + Flask 的遥感影像变化检测模型推理与训练服务，提供单图与批量推理 REST API 以及完整的训练/评估/实验编排工具链。

## 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 语言 | Python | 3.11 – 3.12 |
| 深度学习 | PyTorch (CUDA 11.8) | 2.7 |
| Web 框架 | Flask | 3.x |
| 图像处理 | Pillow, NumPy, matplotlib | — |
| 训练工具 | TensorBoard, scikit-learn, tqdm | — |
| 包管理 | uv | — |
| 需额外依赖 | einops, PyYAML, pandas, scipy, polars | — |

## 目录结构

```
model/
├── api.py                     # Flask 推理服务入口（核心）
├── train.py                   # 训练脚本（YAML 配置文件驱动）
├── test.py                    # 测试/评估脚本
├── workflow.py                # 批量实验编排（扫描 train_config/ 下所有 YAML）
├── plot_lr.py                 # 学习率曲线绘制工具
├── models/
│   ├── model.py               # ModelFactory（模型/优化器/调度器工厂）
│   ├── BIT_CD.py              # BIT（Bitemporal Image Transformer）— ResNet-18 + Transformer
│   ├── DSIFN.py               # DSIFN
│   ├── DTCDSCN.py             # DTCDSCN
│   ├── FC_EF.py               # FC-EF（Fully Convolutional Early Fusion）
│   ├── HAFF.py                # HAFF
│   ├── simple_cnn.py          # SimpleCNN / SimpleCDNet（基线）
│   ├── resnet.py              # ResNet 主干（ResNet-18/34/50）
│   └── help_funcs.py          # Transformer / Attention 基础模块
├── utils/
│   ├── losses.py              # 损失函数（BCE-Dice Loss 等）
│   ├── metric_tool.py         # 评估指标（IoU, F1, Precision, Recall）
│   ├── dataloader.py          # 数据加载器（train/val/test）
│   ├── lr_strategy.py         # 学习率策略工具
│   └── tools.py               # 通用工具函数
├── predict_weights/           # 推理权重目录
│   └── {model_name}/
│       ├── config.yaml        # 模型配置（model 名, image_size, batch_size）
│       └── best.pt            # 模型权重文件
├── train_config/              # 训练配置 YAML 文件（每个模型一个）
├── data/                      # 数据集（train/val/test，含 A/B/label 目录）
├── weights/                   # 旧版权重目录（已迁至 predict_weights/）
├── tensorboard/               # TensorBoard 训练日志
├── tmp/                       # 批量推理临时文件（自动生成）
├── pyproject.toml             # 项目配置（uv + setuptools）
└── requirements.txt           # pip 依赖参考
```

## 对外接口

启动命令：

```bash
python api.py
# 监听 0.0.0.0:5000，debug=False（避免多线程重复加载模型）
```

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查，返回设备类型和已缓存模型列表 |
| POST | `/predict/{model_name}/single` | 单图推理（multipart: `image_a` + `image_b`），返回 JSON |
| POST | `/predict/{model_name}/batch` | 批量推理（multipart: `zip_file`），返回 ZIP |

### POST `/predict/{model_name}/single`

请求（`multipart/form-data`）：
- `image_a` — 灾前影像（光学/OPT）
- `image_b` — 灾后影像（SAR）

响应（`application/json`）：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "mask_base64": "...",           // 二值变化掩码 PNG → base64
    "heatmap_base64": "...",        // Jet 热力图 PNG → base64
    "shape": [256, 256],
    "original_size": [512, 512],
    "model_input_size": [256, 256],
    "inference_time_ms": 12.35,
    "change_pixels": 1024,
    "change_ratio": 1.56
  }
}
```

### POST `/predict/{model_name}/batch`

请求（`multipart/form-data`）：
- `zip_file` — 包含 `A/` 和 `B/` 目录的 ZIP 压缩包（文件名一一对应）

响应（`application/zip`，内包含 `result/` 和 `heatmap/` 目录）。

### 预处理流程

1. PIL 打开 + RGB 转换
2. Resize 至 `config.yaml` 指定的 `image_size`（默认 `[256, 256]`）
3. `ToTensor`（[0,255]→[0,1]）
4. `Normalize(mean=0.5, std=0.5)`（→[-1,1]）

### 模型加载策略

- **按需加载**：第一次请求时从 `predict_weights/{model_name}/` 加载权重到 GPU
- **用完即毁**：每次请求的 `finally` 块调用 `unload_model()` 卸载模型并释放 GPU 显存
- **短期缓存**：若前后请求使用相同模型，直接从内存缓存返回，避免重复加载

## 支持的模型

| 模型 | 论文/方法 | 特点 |
|------|-----------|------|
| BIT | Bitemporal Image Transformer | ResNet-18 + Transformer 编码器-解码器，当前主力 |
| DSIFN | Deep Siamese CNN + Feature Difference | 双路共享权重 |
| DTCDSCN | Dual-Task Constrained | 变化检测 + 语义分割联合 |
| FC-EF | Fully Convolutional Early Fusion | 轻量基线 |
| HAFF | Hierarchical Attention | 多尺度注意力融合 |
| SimpleCNN | 简单 CNN | 极简基线 |
| SimpleCDNet | 简单变化检测网络 | 简化版双路网络 |

## 依赖关系

| 方向 | 模块 | 方式 |
|------|------|------|
| **被调用 ←** | `backend` (Spring Boot :8080 via `InferenceService`) | HTTP multipart，端点 `/predict/{model}/single`、`/predict/{model}/batch` |

模组本身不调用任何其他模块，纯服务端。

## 训练

```bash
# 单模型训练
python train.py --config train_config/BIT.yaml

# 批量实验（扫描 train_config/ 下所有 YAML 顺序执行）
python workflow.py

# 监控
tensorboard --logdir=tensorboard
```

训练配置（YAML）示例：
```yaml
model: BIT
learning_rate: 1e-3
batch_size: 16
epochs: 100
optimizer: AdamW            # AdamW / Adam / SGD / RAdam
scheduler: CosineAnnealing  # CosineAnnealing / CosineWarmRestarts / StepLR / ReduceLROnPlateau / Poly
l2_weight_decay: 0.05
image_size: 256
early_stop: 10
```

支持的优化器：AdamW、Adam、SGD（momentum + nesterov）、RAdam
支持的调度器：CosineAnnealing、CosineWarmRestarts、StepLR、ReduceLROnPlateau、Poly

## 环境安装

```bash
# 使用 uv（推荐，使用清华源 + PyTorch CUDA 11.8 源）
uv pip install -e .

# 或 pip
pip install -r requirements.txt
```

## 注意事项

- 默认使用 GPU，无 GPU 时自动回退 CPU
- `api.py` 使用 `matplotlib.use('Agg')`（非交互后端），适合无桌面环境的服务器
- 批量推理 ZIP 支持嵌套目录结构（自动递归查找 A/B 目录）
- 临时文件存放于 `tmp/` 目录，推理结束后由调用方（Spring Boot）清理
