#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
变化检测模型 Flask 推理服务

路由:
    GET  /health                               — 健康检查
    POST /predict/{model_name}/single           — 单图推理，返回 mask + heatmap (base64 JSON)
    POST /predict/{model_name}/batch            — 批量推理，返回 mask + heatmap (ZIP 下载)

模型加载:
    目录 predict_weights/{model_name}/ 下必须包含 config.yaml 和 best.pt
    config.yaml 需含 image_size、val_batch_size（或 batch_size）
    每次请求用完即卸载，不驻留显存
"""

import os
import io
import base64
import time
import uuid
import zipfile
import yaml
import torch
import numpy as np
from PIL import Image
from flask import Flask, request, jsonify, send_file
from torchvision import transforms

import matplotlib
matplotlib.use('Agg')  # 非交互式后端，适合服务器环境
from matplotlib import colormaps

from models.model import ModelFactory

app = Flask(__name__)

# ==================== 目录 & 设备 ====================

WEIGHTS_DIR = os.path.join(os.path.dirname(__file__), "predict_weights")
TMP_DIR = os.path.join(os.path.dirname(__file__), "tmp")
RESULT_DIR = os.path.join(TMP_DIR, "result")
HEATMAP_DIR = os.path.join(TMP_DIR, "heatmap")
os.makedirs(TMP_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)
os.makedirs(HEATMAP_DIR, exist_ok=True)

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def unload_model(model_name):
    """
    从 model_cache 中移除模型对象并释放 GPU 显存。
    路由 finally 块中调用。
    """
    global model_cache
    if model_name in model_cache:
        entry = model_cache.pop(model_name)
        model = entry["model"]
        del model
        if torch.cuda.is_available():
            torch.cuda.empty_cache()


# ==================== 模型加载（用完即毁） ====================

model_cache = {}   # {"BIT": {"model": nn.Module, "img_size": (H,W)}}


def get_model(model_name):
    """
    从 predict_weights/{model_name}/config.yaml 读配置，加载 best.pt 权重。
    返回 dict: {"model": ..., "img_size": (H,W)}
    若 model_name 已在缓存中直接返回（避免短时间内重复加载）。
    """
    if model_name in model_cache:
        return model_cache[model_name]

    model_dir = os.path.join(WEIGHTS_DIR, model_name)
    config_path = os.path.join(model_dir, "config.yaml")
    weight_path = os.path.join(model_dir, "best.pt")
    if not os.path.isdir(model_dir) or not os.path.exists(config_path) or not os.path.exists(weight_path):
        return None

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    img_size = config.get("image_size", 256)
    if isinstance(img_size, int):
        img_size = (img_size, img_size)
    else:
        img_size = tuple(img_size)

    print(f"[INFO] 加载模型: {config.get('model', model_name)}  image_size={img_size}")
    print(f"[INFO] 权重: {weight_path}")
    print(f"[INFO] 设备: {DEVICE}")

    model = ModelFactory.prepare_model(config.get('model', model_name))
    model.load_state_dict(torch.load(weight_path, map_location=DEVICE))
    model.to(DEVICE)
    model.eval()

    entry = {"model": model, "img_size": img_size}
    model_cache[model_name] = entry
    return entry


# ==================== 图像预处理 & 后处理 ====================

def preprocess_image(image: Image.Image, img_size) -> torch.Tensor:
    """
    PIL RGB 图像 → 模型输入 [1, 3, H, W]
    流程: Resize → ToTensor → Normalize(mean=0.5, std=0.5)
    """
    transform = transforms.Compose([
        transforms.Resize(img_size),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
    ])
    tensor = transform(image)
    return tensor.unsqueeze(0)


def postprocess_prediction(pred_tensor: torch.Tensor) -> np.ndarray:
    """
    模型输出 [1, H, W] → uint8 二值掩码 [H, W]，像素值 0 或 255
    """
    pred = pred_tensor.squeeze(0).cpu().numpy()
    pred = (pred * 255).astype(np.uint8)
    return pred


def mask_to_base64(mask: np.ndarray) -> str:
    """numpy 掩码 → PNG base64"""
    pil_img = Image.fromarray(mask, mode="L")
    buf = io.BytesIO()
    pil_img.save(buf, format="WEBP")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def prob_to_heatmap_base64(prob: np.ndarray) -> str:
    """
    概率图 [H, W] (0~1) → jet 热力图 PNG base64，用于单图推理返回
    """
    cmap = colormaps['jet']
    colored = cmap(prob)                    # [H, W, 4]
    rgb = (colored[:, :, :3] * 255).astype(np.uint8)
    pil_img = Image.fromarray(rgb, mode="RGB")
    buf = io.BytesIO()
    pil_img.save(buf, format="WEBP")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def prob_to_heatmap_png(prob: np.ndarray, save_path: str):
    """
    概率图 [H, W] (0~1) → jet 热力图 PNG 存盘，用于批量推理
    """
    rgb = (colormaps['jet'](prob)[:, :, :3] * 255).astype(np.uint8)
    Image.fromarray(rgb, mode="RGB").save(save_path)


def infer_single(img_a: Image.Image, img_b: Image.Image, model_obj, img_size):
    """
    单图前向推理。
    返回 (mask_np, heatmap_base64, meta_dict)
    """
    tensor_a = preprocess_image(img_a, img_size).to(DEVICE, dtype=torch.float)
    tensor_b = preprocess_image(img_b, img_size).to(DEVICE, dtype=torch.float)

    start_time = time.time()
    with torch.no_grad():
        logits = model_obj(tensor_a, tensor_b)

        if logits.shape[1] > 1:
            prob = torch.softmax(logits, dim=1)[:, -1, ...]  # 二分类：变化类概率
            _, pred = torch.max(logits, 1)
        else:
            prob = torch.sigmoid(logits).squeeze(1)
            pred = (prob > 0.5).long()
    inference_time_ms = round((time.time() - start_time) * 1000, 2)

    mask_np = postprocess_prediction(pred)

    prob_np = prob.squeeze(0).cpu().numpy()
    heatmap_b64 = prob_to_heatmap_base64(prob_np)

    change_pixels = int(np.sum(mask_np == 255))
    total_pixels = mask_np.size
    change_ratio = round(change_pixels / total_pixels * 100, 4)

    meta = {
        "inference_time_ms": inference_time_ms,
        "change_pixels": change_pixels,
        "total_pixels": total_pixels,
        "change_ratio": change_ratio,
    }
    return mask_np, heatmap_b64, meta


# ==================== ZIP 中查找 A/B 目录 ====================

def find_ab_dirs(root_dir: str):
    """
    解压目录下查找 A/ 和 B/ 图片目录。
    支持:
        root_dir/
        ├── A/     ← 灾前
        └── B/     ← 灾后
    或 ZIP 包了一层根目录:
        root_dir/
        └── some_dir/
            ├── A/
            └── B/
    """
    a_dir = os.path.join(root_dir, "A")
    b_dir = os.path.join(root_dir, "B")
    if os.path.isdir(a_dir) and os.path.isdir(b_dir):
        return a_dir, b_dir

    for entry in os.listdir(root_dir):
        sub_path = os.path.join(root_dir, entry)
        if os.path.isdir(sub_path):
            sub_a = os.path.join(sub_path, "A")
            sub_b = os.path.join(sub_path, "B")
            if os.path.isdir(sub_a) and os.path.isdir(sub_b):
                return sub_a, sub_b
    return None, None


# ==================== API 路由 ====================


@app.route("/health", methods=["GET"])
def health():
    """健康检查：设备类型、当前已缓存模型"""
    return jsonify({
        "status": "ok",
        "device": str(DEVICE),
        "models": list(model_cache.keys())
    })


# ---- 单图推理 ------------------------------------------------------------

@app.route("/predict/<model_name>/single", methods=["POST"])
def predict_single_by_model(model_name):
    """
    单图推理。
    multipart: image_a (灾前) + image_b (灾后)
    返回 JSON: mask_base64 + heatmap_base64 + 变化统计
    """
    if "image_a" not in request.files or "image_b" not in request.files:
        return jsonify({"code": 400, "message": "缺少 image_a 或 image_b 文件"}), 400

    entry = get_model(model_name)
    if entry is None:
        return jsonify({"code": 400, "message": f"未知模型: {model_name}"}), 400

    model_obj = entry["model"]
    img_size = entry["img_size"]

    try:
        file_a = request.files["image_a"]
        file_b = request.files["image_b"]

        img_a = Image.open(file_a.stream).convert("RGB")
        img_b = Image.open(file_b.stream).convert("RGB")
        original_size = [img_a.height, img_a.width]

        mask_np, heatmap_b64, meta = infer_single(img_a, img_b, model_obj, img_size)
        mask_b64 = mask_to_base64(mask_np)

        return jsonify({
            "code": 200,
            "message": "success",
            "data": {
                "mask_base64": mask_b64,
                "heatmap_base64": heatmap_b64,
                "shape": list(mask_np.shape),
                "original_size": original_size,
                "model_input_size": list(img_size),
                **meta,
            }
        })
    except Exception as e:
        return jsonify({"code": 500, "message": f"推理失败: {str(e)}"}), 500
    finally:
        unload_model(model_name)


# ---- 批量推理 ------------------------------------------------------------

@app.route("/predict/<model_name>/batch", methods=["POST"])
def predict_batch_by_model(model_name):
    """
    批量推理。SpringBoot 已按 batchSize 分批，这里直接一次性推理。
    multipart: zip_file（内含 A/ 和 B/ 目录，文件名一一对应）
    流程:
        1. 解压 → 收集有效图片对 → 全部预处理为张量
        2. 一次 GPU forward
        3. 保存 mask + heatmap WEBP 到 result/ 和 heatmap/
        4. 打包 ZIP 返回
    """
    entry = get_model(model_name)
    if entry is None:
        return jsonify({"code": 400, "message": f"未知模型: {model_name}"}), 400

    model_obj = entry["model"]
    img_size = entry["img_size"]

    if "zip_file" not in request.files:
        return jsonify({"code": 400, "message": "缺少 zip_file 文件"}), 400

    tmp_id = str(uuid.uuid4())
    extract_dir = os.path.join(TMP_DIR, tmp_id)
    os.makedirs(extract_dir, exist_ok=True)

    try:
        file = request.files["zip_file"]
        file.save(os.path.join(TMP_DIR, f"{tmp_id}_upload.zip"))

        with zipfile.ZipFile(os.path.join(TMP_DIR, f"{tmp_id}_upload.zip"), 'r') as zf:
            zf.extractall(extract_dir)

        a_dir, b_dir = find_ab_dirs(extract_dir)
        if a_dir is None or b_dir is None:
            return jsonify({"code": 400, "message": "zip 文件中找不到 A/ 和 B/ 目录"}), 400

        tensors_a, tensors_b, valid_names = [], [], []
        for filename in sorted(os.listdir(a_dir)):
            if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff', '.tif')):
                continue
            a_path = os.path.join(a_dir, filename)
            b_path = os.path.join(b_dir, filename)
            if not os.path.isfile(b_path):
                continue

            name, _ = os.path.splitext(filename)
            valid_names.append(name)
            tensors_a.append(preprocess_image(Image.open(a_path).convert("RGB"), img_size))
            tensors_b.append(preprocess_image(Image.open(b_path).convert("RGB"), img_size))

        if not valid_names:
            return jsonify({"code": 400, "message": "A/ 和 B/ 目录中没有匹配的图像对"}), 400

        # 一次前向推理（SpringBoot 已按 batchSize 分批）
        batch_a = torch.cat(tensors_a, dim=0).to(DEVICE, dtype=torch.float)
        batch_b = torch.cat(tensors_b, dim=0).to(DEVICE, dtype=torch.float)

        with torch.no_grad():
            logits = model_obj(batch_a, batch_b)

        if logits.shape[1] > 1:
            prob = torch.softmax(logits, dim=1)[:, -1, ...]
            _, pred = torch.max(logits, 1)
        else:
            prob = torch.sigmoid(logits).squeeze(1)
            pred = (prob > 0.5).long()

        pred_all = pred.cpu()
        prob_all = prob.cpu()

        # 保存 mask 和 heatmap 到磁盘
        for i, name in enumerate(valid_names):
            mask_np = postprocess_prediction(pred_all[i])
            Image.fromarray(mask_np, mode="L").save(
                os.path.join(RESULT_DIR, f"{name}.webp"))
            prob_to_heatmap_png(prob_all[i].numpy(),
                                os.path.join(HEATMAP_DIR, f"{name}.webp"))

        # 打包 result + heatmap 为 ZIP
        result_zip_path = os.path.join(TMP_DIR, f"{tmp_id}_result.zip")
        with zipfile.ZipFile(result_zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for fname in os.listdir(RESULT_DIR):
                zf.write(os.path.join(RESULT_DIR, fname), arcname=f"result/{fname}")
            for fname in os.listdir(HEATMAP_DIR):
                zf.write(os.path.join(HEATMAP_DIR, fname), arcname=f"heatmap/{fname}")

        return send_file(
            result_zip_path,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"{model_name}_result.zip"
        )

    except Exception as e:
        return jsonify({"code": 500, "message": f"批量推理失败: {str(e)}"}), 500
    finally:
        # 清理临时文件
        import shutil
        for path in [os.path.join(TMP_DIR, f"{tmp_id}_upload.zip"), extract_dir]:
            try:
                if os.path.isfile(path):
                    os.remove(path)
                elif os.path.isdir(path):
                    shutil.rmtree(path)
            except Exception:
                pass
        for fname in os.listdir(RESULT_DIR):
            try:
                os.remove(os.path.join(RESULT_DIR, fname))
            except Exception:
                pass
        for fname in os.listdir(HEATMAP_DIR):
            try:
                os.remove(os.path.join(HEATMAP_DIR, fname))
            except Exception:
                pass
        unload_model(model_name)


# ==================== 启动 ====================

if __name__ == "__main__":
    # 监听所有网卡，debug=False 避免多线程重复加载模型
    app.run(host="0.0.0.0", port=5000, debug=False)
