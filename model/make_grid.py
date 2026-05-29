#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生成 6×7 网格对比图：OPT、SAR、HAFF、DSIFN、FC-EF、BIT
配色：黑=TP(正确检测)  白=TN(正确未变)  红=FN(漏检)  绿=FP(虚检)
"""

import os
import torch
import numpy as np
import yaml
from PIL import Image
import matplotlib.pyplot as plt
import torchvision.transforms.functional as TF
from models.model import ModelFactory

# ── 配置 ──
DATA_ROOT = r"D:\Desktop\CAU"
SAMPLES = ["12013.png", "17808.png", "340.png", "12879.png", "11902.png", "104.png"]

MODELS = [
    ("weights/model_1", "BIT-BGM"),
    ("weights/model_2", "DSIFN"),
    ("weights/model_3", "FC_EF"),
    ("weights/model_4", "HAFF"),
]

OUTPUT_BASE = "pictures/grid_comparison"
OUTPUT_PNG = OUTPUT_BASE + ".png"
OUTPUT_SVG = OUTPUT_BASE + ".svg"
IMG_SIZE = (256, 256)
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'


def load_model(model_path):
    """加载模型及权重"""
    with open(os.path.join(model_path, "config.yaml"), encoding='utf-8') as f:
        config = yaml.safe_load(f)
    model_name = config.get('model', 'BIT')
    model = ModelFactory.prepare_model(model_name)
    state = torch.load(os.path.join(model_path, "best.pt"), map_location=DEVICE)
    if any(k.startswith('bia.') for k in state):
        state = {k.replace('bia.', 'bgm.', 1): v for k, v in state.items()}
    model.load_state_dict(state)
    model.to(DEVICE).eval()
    return model, model_name


def run_inference(model, a_path, b_path):
    """对单张图片做推理，返回 pred array (H, W) 值 0/1"""
    def load(img_path):
        img = Image.open(img_path).convert('RGB').resize(IMG_SIZE)
        img = TF.normalize(TF.to_tensor(img), [0.5]*3, [0.5]*3)
        return img.unsqueeze(0).to(DEVICE)
    a, b = load(a_path), load(b_path)
    with torch.no_grad():
        logits = model(a, b)
    if logits.shape[1] > 1:
        _, pred = torch.max(logits, 1)
    else:
        pred = (torch.sigmoid(logits) > 0.5).long()
    return pred.squeeze(0).cpu().numpy()


def colorize(pred, gt):
    """黑=TP, 白=TN, 红=FN, 绿=FP"""
    h, w = pred.shape
    rgb = np.full((h, w, 3), 255, dtype=np.uint8)  # 默认白色 (TN)
    tp = (pred == 1) & (gt == 1)
    fn = (pred == 0) & (gt == 1)
    fp = (pred == 1) & (gt == 0)
    rgb[tp] = [0, 0, 0]        # 黑
    rgb[fn] = [255, 0, 0]      # 红 — 漏检
    rgb[fp] = [0, 255, 0]      # 绿 — 虚检
    return rgb


def load_raw(path):
    """加载原图 (RGB, uint8)"""
    return np.array(Image.open(path).convert('RGB').resize(IMG_SIZE))


def load_label(path):
    """加载标签 >0 → 1"""
    label = np.array(Image.open(path).convert('L').resize(IMG_SIZE))
    return (label > 0).astype(np.int64)


def main():
    os.makedirs(os.path.dirname(OUTPUT_PNG) or '.', exist_ok=True)

    # 加载所有模型
    print("加载模型中...")
    models = []
    for path, name in MODELS:
        model, _ = load_model(path)
        models.append((name, model))
        print(f"  {name} OK")

    # 创建网格：1行标题 + 6行图片 × 6列
    nrows, ncols = 7, 6
    fig, axes = plt.subplots(nrows, ncols, figsize=(ncols * 1.8, nrows * 1.5),
                             gridspec_kw={'height_ratios': [0.35] + [1]*6})
    fig.subplots_adjust(wspace=0.02, hspace=0.02)

    column_names = ["OPT", "SAR"] + [m[0] for m in models]

    for row in range(nrows):
        for col in range(ncols):
            ax = axes[row][col]
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)

            if row == 0:
                # ── 薄标题行 ──
                ax.text(0.5, 0.5, column_names[col], ha='center', va='center',
                        fontsize=13, fontfamily='Times New Roman')
            else:
                # ── 图片行 ──
                sample = SAMPLES[row - 1]
                data_dir = os.path.join(DATA_ROOT, 'train')

                if col == 0:
                    img = load_raw(os.path.join(data_dir, 'A', sample))
                    ax.imshow(img)
                elif col == 1:
                    img = load_raw(os.path.join(data_dir, 'B', sample))
                    ax.imshow(img)
                else:
                    model_name = column_names[col]
                    model = [m for n, m in models if n == model_name][0]
                    pred = run_inference(
                        model,
                        os.path.join(data_dir, 'A', sample),
                        os.path.join(data_dir, 'B', sample)
                    )
                    gt = load_label(os.path.join(data_dir, 'label', sample))
                    result = colorize(pred, gt)
                    ax.imshow(result)

    plt.savefig(OUTPUT_PNG, dpi=300, bbox_inches='tight', pad_inches=0)
    plt.savefig(OUTPUT_SVG, format='svg', bbox_inches='tight', pad_inches=0)
    print(f"\n已保存: {OUTPUT_PNG}")
    print(f"已保存: {OUTPUT_SVG}")


if __name__ == "__main__":
    main()
