#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简易推理服务 — 不做任何模型处理，直接返回原文件。
用于前端联调或后端接口测试，跳过 GPU 推理依赖。
"""

import os
import io
import base64
import zipfile
from PIL import Image
from flask import Flask, request, jsonify, send_file

app = Flask(__name__)

TMP_DIR = os.path.join(os.path.dirname(__file__), "tmp")
os.makedirs(TMP_DIR, exist_ok=True)


# ==================== API 路由 ====================


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "device": "cpu", "models": ["mock"]})


@app.route("/predict/<model_name>/single", methods=["POST"])
def predict_single(model_name):
    if "image_a" not in request.files or "image_b" not in request.files:
        return jsonify({"code": 400, "message": "缺少 image_a 或 image_b 文件"}), 400

    file_b = request.files["image_b"]
    img = Image.open(file_b.stream).convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="WEBP")
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode("utf-8")

    return jsonify({
        "code": 200,
        "message": "success",
        "data": {
            "mask_base64": img_b64,
            "heatmap_base64": img_b64,
            "shape": [img.height, img.width],
            "original_size": [img.height, img.width],
            "inference_time_ms": 0,
            "change_pixels": 0,
            "change_ratio": 0,
        }
    })


@app.route("/predict/<model_name>/batch", methods=["POST"])
def predict_batch(model_name):
    if "zip_file" not in request.files:
        return jsonify({"code": 400, "message": "缺少 zip_file"}), 400

    file = request.files["zip_file"]
    return send_file(
        io.BytesIO(file.read()),
        mimetype="application/zip",
        as_attachment=True,
        download_name=f"{model_name}_result.zip"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
