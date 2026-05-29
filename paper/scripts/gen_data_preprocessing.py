#!/usr/bin/env python3
"""Generate data_preprocessing.svg -- augmentation effect demo grid"""

import os
import random
import numpy as np
from PIL import Image, ImageFilter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(42)
np.random.seed(42)

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "diagrams")
RSVG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rsvg", "rsvg-convert.exe")

C_TEXT = "#000000"


def apply_aug(img, col_idx, is_label):
    """Apply augmentation matching column index."""
    if col_idx == 0:          # 原始
        return img
    elif col_idx == 1:        # 水平翻转
        return img.transpose(Image.FLIP_LEFT_RIGHT)
    elif col_idx == 2:        # 旋转90°
        return img.rotate(90, expand=True)
    elif col_idx == 3:        # 缩放裁剪
        scale = random.uniform(1.0, 1.2)
        w, h = img.size
        nw, nh = int(w * scale), int(h * scale)
        interp = Image.NEAREST if is_label else Image.BICUBIC
        scaled = img.resize((nw, nh), interp)
        left = random.randint(0, max(0, nw - w))
        top = random.randint(0, max(0, nh - h))
        return scaled.crop((left, top, left + w, top + h))
    elif col_idx == 4:        # 高斯模糊
        return img.filter(ImageFilter.GaussianBlur(radius=2.5))
    elif col_idx == 5:        # 色彩抖动
        if is_label or img.mode == "L":
            return img
        # manual colour jitter to avoid torchvision import
        from PIL import ImageEnhance
        img = ImageEnhance.Brightness(img).enhance(random.uniform(0.7, 1.3))
        img = ImageEnhance.Contrast(img).enhance(random.uniform(0.7, 1.3))
        img = ImageEnhance.Color(img).enhance(random.uniform(0.7, 1.3))
        return img


def build_figure():
    # ── load images ──
    img_A = Image.open(os.path.join(DATA_DIR, "A", "1.png")).convert("RGB")
    img_B_raw = Image.open(os.path.join(DATA_DIR, "B", "1.png"))
    img_B = img_B_raw.convert("RGB")
    label = Image.fromarray((np.array(img_B_raw) < 80).astype(np.uint8) * 255)

    # ── layout ──
    aug_names = ["原始", "水平翻转", "旋转90°", "缩放裁剪", "高斯模糊", "色彩抖动"]
    rows_data = [
        (img_A,  "灾前光学 (A)\nRGB 3通道",   False, None),
        (img_B,  "灾后SAR (B)\n灰度→RGB 3通道", False, "gray"),
        (label,  "变化标签 (L)\n灰度 1通道",    True,  "gray"),
    ]
    nrows, ncols = len(rows_data), len(aug_names)

    fig, axes = plt.subplots(nrows, ncols, figsize=(18, 8.5), facecolor="white")
    fig.subplots_adjust(left=0.02, right=0.99, top=0.99, bottom=0.01, wspace=0.04, hspace=0.15)

    for row, (img_src, row_label, is_label, cmap) in enumerate(rows_data):
        for col, aug_name in enumerate(aug_names):
            ax = axes[row][col]
            aug_img = apply_aug(img_src, col, is_label)
            ax.imshow(aug_img, cmap=cmap)
            ax.set_xticks([])
            ax.set_yticks([])

            # column header on first row
            if row == 0:
                ax.set_title(aug_name, fontsize=36, fontfamily="SimSun",
                             color=C_TEXT, pad=8)

        # no row labels

    # no suptitle

    return fig


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    out_svg = os.path.join(OUT_DIR, "data_preprocessing.svg")
    out_png = os.path.join(OUT_DIR, "data_preprocessing.png")

    fig = build_figure()
    fig.savefig(out_svg, format="svg", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)
    print(f"Generated SVG: {out_svg}")

    if os.path.exists(RSVG):
        import subprocess
        subprocess.run([RSVG, "-o", out_png, "-w", "2400", out_svg], check=True)
        print(f"Generated PNG: {out_png}")
    else:
        print(f"rsvg-convert not found, skipping PNG")


if __name__ == "__main__":
    main()
