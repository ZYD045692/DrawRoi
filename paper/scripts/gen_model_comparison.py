#!/usr/bin/env python3
"""Generate model_comparison.svg -- grouped bar chart of 4 models x 5 metrics"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "diagrams")
RSVG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rsvg", "rsvg-convert.exe")

# ==================== 数据准备 ====================
models = ['BIT', 'FC-EF', 'HAFF', 'DSIFN']
metrics = ['Acc', 'Pre', 'Recall', 'F1', 'IoU']
data = {
    'BIT':    [98.54, 89.70, 89.15, 89.61, 82.00],
    'FC-EF':  [98.36, 88.40, 88.38, 88.39, 79.31],
    'HAFF':   [97.71, 85.44, 87.56, 86.49, 79.39],
    'DSIFN':  [97.13, 87.52, 86.59, 87.06, 78.51]
}

# 配色方案：低饱和度温暖色调，DSIFN用较深的橄榄绿以确保对比度
colors = ['#C68B5E', '#A3B18A', '#D4C5A9', '#7B8B6F']
# BIT: 暖棕  |  FC-EF: 灰绿  |  HAFF: 浅卡其  |  DSIFN: 深橄榄绿

# ==================== 绘图 ====================
fig, ax = plt.subplots(figsize=(12, 7))

x = np.arange(len(metrics))      # 指标位置：[0, 1, 2, 3, 4]
width = 0.18                     # 单个柱子宽度
gap = 0.02                       # 组内柱间距

# 绘制每个模型的分组柱子
for i, model in enumerate(models):
    # 计算偏移量，使4个柱子以每个指标为中心对称分布
    offset = (i - len(models)/2) * (width + gap) + (width + gap)/2
    bars = ax.bar(x + offset, data[model], width,
                  label=model, color=colors[i],
                  edgecolor='white', linewidth=0.5)

    # 在柱子上方标注数值
    for bar, val in zip(bars, data[model]):
        ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.8,
                f'{val:.2f}', ha='center', va='bottom',
                fontsize=8.5, color='#4A4A4A')

# ==================== 样式设置 ====================
ax.set_ylabel('Performance (%)', fontsize=13, color='#333333')
ax.set_xticks(x)
ax.set_xticklabels(metrics, fontsize=12, color='#333333')
ax.set_ylim(70, 102)

# 图例
ax.legend(loc='upper right', fontsize=10, frameon=True,
          facecolor='white', edgecolor='#CCCCCC')

# 边框美化
for spine in ax.spines.values():
    spine.set_color('#CCCCCC')
ax.tick_params(colors='#666666')

# ==================== 保存 ====================
os.makedirs(OUT_DIR, exist_ok=True)
out_svg = os.path.join(OUT_DIR, "model_comparison.svg")
out_png = os.path.join(OUT_DIR, "model_comparison.png")

plt.tight_layout()
plt.subplots_adjust(bottom=0.1)
fig.savefig(out_svg, format="svg", bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"Generated SVG: {out_svg}")

if os.path.exists(RSVG):
    import subprocess
    subprocess.run([RSVG, "-o", out_png, "-w", "2400", out_svg], check=True)
    print(f"Generated PNG: {out_png}")
else:
    print("rsvg-convert not found, skipping PNG")
