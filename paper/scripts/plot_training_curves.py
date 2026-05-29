import csv
import os
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

TNR = FontProperties(family='Times New Roman', size=20)
SIMSUN = FontProperties(family='SimSun', size=20)

plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.sans-serif"] = ["SimSun"]
plt.rcParams["font.size"] = 20

MODELS = [
    ("model_1", "BGM-BIT"),
    ("model_2", "DSIFN"),
    ("model_3", "FC_EF"),
    ("model_4", "HAFF"),
]

BASE_DIR = "model/weights"
OUT_DIR = "paper/output/diagrams"
OUT_NAME = "training_curves"
OUT_SVG = os.path.join(OUT_DIR, f"{OUT_NAME}.svg")
OUT_PNG = os.path.join(OUT_DIR, f"{OUT_NAME}.png")

# ==================== 配色 ====================
COLOR_TRAIN_LOSS = '#A65E44'   # 深棕
COLOR_VAL_LOSS   = '#4D7C5E'   # 森林绿
COLOR_VAL_IOU    = '#4A6B8A'   # 钢蓝
COLOR_GRID       = '#E0E0E0'
COLOR_SPINE      = '#CCCCCC'


def load_csv(path):
    epochs, train_losses, val_losses, val_ious = [], [], [], []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            epochs.append(int(row["epoch"]))
            train_losses.append(float(row["train_losses"]))
            val_losses.append(float(row["val_losses"]))
            val_ious.append(float(row["val_IoUs"]))
    return epochs, train_losses, val_losses, val_ious


fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()

for idx, (model_dir, model_name) in enumerate(MODELS):
    ax = axes[idx]
    epochs, train_losses, val_losses, val_ious = load_csv(
        f"{BASE_DIR}/{model_dir}/train_logs.csv"
    )

    ax_loss = ax
    ax_iou = ax.twinx()

    # 绘制曲线
    l1, = ax_loss.plot(epochs, train_losses, color=COLOR_TRAIN_LOSS,
                       label="训练损失", linewidth=1.3, solid_capstyle='round')
    l2, = ax_loss.plot(epochs, val_losses, color=COLOR_VAL_LOSS,
                       label="验证损失", linewidth=1.3, solid_capstyle='round')
    l3, = ax_iou.plot(epochs, val_ious, color=COLOR_VAL_IOU,
                      label="验证IoU", linewidth=1.5, linestyle='-',
                      solid_capstyle='round')

    # ---- 左Y轴（Loss）----
    ax_loss.set_xlabel("Epoch", fontproperties=TNR)
    ax_loss.set_ylabel("Metric", fontproperties=TNR)
    ax_loss.tick_params(axis='y', labelcolor='black', colors='black')
    ax_loss.tick_params(axis='x', colors='black')

    # ---- 右Y轴（IoU）：无刻度值 ----
    ax_iou.tick_params(axis='y', labelleft=False, left=False,
                       labelright=False, right=False)

    # ---- 标题 ----
    ax_loss.set_title(model_name, fontproperties=TNR, fontweight='bold', pad=12)

    # ---- 图例（文字黑色）----
    lines = [l1, l2, l3]
    labels = [l.get_label() for l in lines]
    ax_loss.legend(lines, labels, loc='upper right',
                   frameon=True, facecolor='white', edgecolor='#DDDDDD',
                   fancybox=True, framealpha=0.92,
                   labelcolor='black')

    # ---- 网格 ----
    ax_loss.grid(True, which='major', linestyle='--', alpha=0.5, color=COLOR_GRID)
    ax_loss.set_axisbelow(True)

    # ---- 边框 ----
    for spine in ax_loss.spines.values():
        spine.set_color(COLOR_SPINE)
        spine.set_linewidth(0.8)
    for spine in ax_iou.spines.values():
        spine.set_color(COLOR_SPINE)
        spine.set_linewidth(0.8)

    # ---- Y轴范围统一为[0,1] ----
    ax_loss.set_ylim(0, 1)
    ax_iou.set_ylim(0, 1)

plt.tight_layout(pad=2.5)

# 保存
os.makedirs(OUT_DIR, exist_ok=True)
fig.savefig(OUT_SVG, format="svg", bbox_inches='tight', facecolor='white')
print(f"Saved SVG to {OUT_SVG}")

fig.savefig(OUT_PNG, dpi=300, bbox_inches='tight', facecolor='white')
print(f"Saved PNG to {OUT_PNG}")