# model — PyTorch 推理与训练服务

基于 PyTorch 2.7 + Flask 3 的遥感影像变化检测模型服务，提供单图与批量推理 REST API 以及完整的训练/评估/实验编排工具链。

---

## 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 语言 | Python | 3.11 – 3.12 |
| 深度学习 | PyTorch (CUDA 11.8) | 2.7 |
| Web 框架 | Flask | 3.x |
| 图像处理 | Pillow, NumPy, matplotlib | — |
| 训练工具 | TensorBoard, scikit-learn, tqdm | — |
| 包管理 | uv | — |

## 推理服务

### 推理流程

```mermaid
flowchart LR
    A["前端上传<br/>OPT + SAR"] --> B["Resize 256×256"]
    B --> C["ToTensor<br/>[0,255]→[0,1]"]
    C --> D["Normalize<br/>mean=0.5, std=0.5"]
    D --> E["模型前向推理"]
    E --> F{"输出通道 > 1?"}
    F -->|是| G["Softmax<br/>取变化类概率"]
    F -->|否| H["Sigmoid"]
    G --> I["阈值 0.5 →<br/>二值掩码"]
    H --> I
    I --> J["Jet 热力图"]
    J --> K{"单图?"}
    K -->|是| L["返回 base64 JSON"]
    K -->|否| M["打包 ZIP 返回"]
```

### API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查，返回设备类型和已缓存模型列表 |
| POST | `/predict/{model_name}/single` | 单图推理 (multipart: `image_a` + `image_b`) |
| POST | `/predict/{model_name}/batch` | 批量推理 (multipart: `zip_file`) |

### POST `/predict/{model_name}/single`

请求（`multipart/form-data`）：
- `image_a` — 灾前影像（光学/OPT）
- `image_b` — 灾后影像（SAR）

响应 (`application/json`)：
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

响应：`application/zip`，内含 `result/`（掩码 WEBP）和 `heatmap/`（热力图 WEBP）。

### 模型加载策略

```
按需加载: 首次请求从 predict_weights/{model_name}/ 加载权重到 GPU
用完即毁: finally 块调用 unload_model() 卸载 + torch.cuda.empty_cache()
短期缓存: 连续相同模型请求从内存缓存返回，避免重复加载磁盘
```

### 预处理流程

1. PIL 打开 + RGB 转换
2. Resize 至 `config.yaml` 指定的 `image_size`（默认 `256×256`）
3. `ToTensor`：像素值 `[0,255]` → `[0,1]`
4. `Normalize(mean=0.5, std=0.5)`：归一化到 `[-1,1]`

### 后处理

- 若模型输出通道数 > 1（如 DTCDSCN）：`Softmax` 取变化类概率
- 否则：`Sigmoid` 压缩到 `[0,1]`
- 阈值 `0.5` 分割 → uint8 二值掩码（0 或 255）
- 概率图 → Jet colormap → RGB 热力图

## 目录结构

```
model/
├── api.py                     # Flask 推理服务入口（核心）
│                              # 路由: /health, /predict/{model}/single, /predict/{model}/batch
├── train.py                   # 训练脚本（YAML 配置文件驱动）
├── test.py                    # 测试/评估脚本（加载权重评估指标）
├── preview.py                 # 推理预览：生成 TP/TN/FP/FN 彩色可视化图（单张或批量）
├── make_grid.py               # 多模型对比网格图：6×6 网格对比 BIT/DSIFN/FC-EF/HAFF 预测
├── workflow.py                # 批量实验编排（扫描 train_config/ 下所有 YAML 顺序执行）
├── plot_lr.py                 # 学习率曲线绘制工具
│
├── models/                    # 模型架构定义
│   ├── model.py               # ModelFactory（模型/优化器/调度器工厂函数）
│   ├── BIT_CD.py              # BIT — ResNet-18 + Transformer (Bitemporal Image Transformer)
│   ├── DSIFN.py               # DSIFN — 交互式特征融合双路网络
│   ├── DTCDSCN.py             # DTCDSCN — 变化检测 + 语义分割联合
│   ├── FC_EF.py               # FC-EF — 经典全卷积早期融合
│   ├── HAFF.py                # HAFF — 分层注意力特征融合
│   ├── simple_cnn.py          # SimpleCNN / SimpleCDNet（基线对比）
│   ├── resnet.py              # ResNet 主干网络（ResNet-18/34/50）
│   └── help_funcs.py          # Transformer / Attention 基础模块
│
├── utils/                     # 训练工具
│   ├── losses.py              # 损失函数（BCE-Dice Loss 等）
│   ├── metric_tool.py         # 评估指标（IoU, F1, Precision, Recall, OA）
│   ├── dataloader.py          # 数据加载器（train/val/test）
│   ├── dataset_BIT.py         # BIT 格式数据集
│   ├── transformer.py         # 数据增强
│   ├── lr_strategy.py         # 学习率策略工具
│   ├── scheduler.py           # 自定义调度器
│   ├── tools.py               # 通用工具函数
│   ├── split_data.py          # 数据集划分工具
│   └── create_filelists.py    # 文件列表生成
│
├── predict_weights/           # 推理权重目录
│   └── {model_name}/
│       ├── config.yaml        # 模型配置（model名, image_size, batch_size）
│       └── best.pt            # 模型权重文件
│
├── train_config/              # 训练配置文件（YAML）
│   ├── BIT.yaml
│   ├── DSIFN.yaml
│   ├── DTCDSCN.yaml
│   ├── FC_EF.yaml
│   └── HAFF.yaml
│
├── data/                      # 数据集（train/val/test, 含 A/B/label 目录）
├── weights/                   # 历史权重存档
├── tensorboard/               # TensorBoard 训练日志
├── pictures/                  # 推理预览与网格图输出目录
├── tmp/                       # 批量推理临时文件（自动生成与清理）
│   └── convert_bia_to_bgm.py  # 权重 key 名 bia → bgm 转换工具
│
├── pyproject.toml             # 项目配置（uv + setuptools）
└── requirements.txt           # pip 依赖参考
```

## 支持的模型架构

| 模型 | 特点 | 适用场景 |
|------|------|---------|
| **BIT** | ResNet-18 + Transformer 编码器-解码器结构 | 主力模型，全局上下文建模能力强 |
| **DSIFN** | 双路共享权重 Siamese 网络 + 交互式特征差异融合 | 双时相特征交互 |
| **DTCDSCN** | 变化检测 + 语义分割双任务联合学习 | 需要语义辅助的场景 |
| **FC-EF** | 通道拼接早期融合 + 全卷积 U-Net 结构 | 轻量基线，推理速度快 |
| **HAFF** | 分层注意力特征融合（多尺度 Attention） | 多尺度变化敏感 |
| **SimpleCNN** | 极简卷积基线 | 快速实验对比 |
| **SimpleCDNet** | 简化双路 Siamese 网络 | 基线参考 |

## 训练系统

### 使用方法

```bash
# 单模型训练
python train.py --config train_config/BIT.yaml

# 批量实验（顺序执行全部 train_config/*.yaml）
python workflow.py

# 监控训练
tensorboard --logdir=tensorboard
```

### 训练配置示例

```yaml
# train_config/BIT.yaml
model: "BIT"
device: "cuda"
model_save_dir: "weights"
tensorboard_dir: "tensorboard"
data: "./data"
early_stop: 20
random_seed: 42
batch_size: 12
val_batch_size: 12
epochs: 150
learning_rate: 0.001
l2_weight_decay: 0.05
image_size: 256
scheduler: null              # 可选: CosineAnnealing / CosineWarmRestarts / StepLR / ReduceLROnPlateau / Poly
optimizer: "AdamW"           # 可选: AdamW / Adam / SGD / RAdam
```

### 训练系统特性

| 特性 | 说明 |
|------|------|
| 优化器 | AdamW / Adam / SGD (momentum + nesterov) / RAdam |
| 调度器 | CosineAnnealing / CosineWarmRestarts / StepLR / ReduceLROnPlateau / Poly |
| 损失函数 | `Bce_DiceLoss` — BCE + Dice 联合损失 |
| 评估指标 | IoU, F1, Precision, Recall, OA |
| 早停 | 验证集指标连续 N 轮不提升时停止 |
| 自动版本管理 | `weights/model_1/` → `model_2/` → ... |
| TensorBoard | 记录 loss、指标、学习率曲线、预测可视化 |
| 实验编排 | `workflow.py` 自动遍历所有 YAML 配置顺序执行，适合对比实验 |

## 可视化工具

| 脚本 | 功能 | 用法示例 |
|------|------|---------|
| `preview.py` | 对指定数据文件夹进行推理，生成 TP/TN/FP/FN 彩色可视化图。支持单张或批量。配色：白=TN, 黑=TP, 红=FN, 绿=FP | `uv run preview.py --data_path D:/CAU/test --model_save_path weights/model_1 --name 102.png` |
| `make_grid.py` | 多模型对比网格图：6 列（OPT、SAR、HAFF、DSIFN、FC-EF、BIT）× 6 行样本，输出学术论文级对比图。配色：白=TN, 黑=TP, 红=FN, 绿=FP | `uv run make_grid.py`（输出到 `pictures/grid_comparison.png` + `.svg`） |

## 依赖关系

| 方向 | 模块 | 方式 |
|------|------|------|
| **被调用 ←** | `backend` (Spring Boot :8080) | HTTP multipart (`/predict/{model}/single`, `/predict/{model}/batch`) |

model 服务本身不依赖任何其他模块，可独立部署和运行。

## 环境安装

```bash
cd model

# 使用 uv（推荐，清华源 + PyTorch CUDA 11.8 源）
uv pip install -e .

# 或 pip
pip install -r requirements.txt
```

## 启动

```bash
python api.py
# 监听 0.0.0.0:5000, debug=False
```

## 注意事项

- 默认使用 GPU，无 GPU 时自动回退 CPU
- `api.py` 使用 `matplotlib.use('Agg')`（非交互后端），适合无桌面环境的服务器
- 批量推理 ZIP 支持嵌套目录结构（自动递归查找 A/B 目录），也支持单层根目录下直接有 A/B 文件夹
- 临时文件存放于 `tmp/` 目录，推理结束后在 finally 块中清理
- 权重文件需放在 `predict_weights/{model_name}/` 目录下，包含 `config.yaml` 和 `best.pt`
- 支持 7 种模型架构，但推理只需要 5 个主流模型（BIT/DSIFN/FC-EF/HAFF/DTCDSCN）的权重文件
