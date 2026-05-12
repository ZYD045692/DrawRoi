import csv
import os
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

MODELS = [
    ("model_1", "BIT"),
    ("model_2", "DSIFN"),
    ("model_3", "FC_EF"),
    ("model_4", "HAFF"),
]

BASE_DIR = "model/weights"
OUT_DIR = "paper/output/diagrams"
OUT_NAME = "training_curves"
OUT_SVG = os.path.join(OUT_DIR, f"{OUT_NAME}.svg")
OUT_PNG = os.path.join(OUT_DIR, f"{OUT_NAME}.png")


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

    ax2 = ax.twinx()
    ax2.set_yticks([])
    l1, = ax.plot(epochs, train_losses, color="#1f77b4", label="训练损失", linewidth=1.2)
    l2, = ax.plot(epochs, val_losses, color="#ff7f0e", label="验证损失", linewidth=1.2)
    l3, = ax2.plot(epochs, val_ious, color="#9467bd", label="验证IoU", linewidth=1.2)

    ax.set_xlabel("Epoch", fontsize=12)
    ax.set_ylabel("Metric", fontsize=12)
    ax.set_title(f"{model_name}模型训练曲线")

    lines = [l1, l2, l3]
    labels = [l.get_label() for l in lines]
    ax.legend(lines, labels, loc="center right")

plt.tight_layout()
fig.savefig(OUT_SVG, format="svg")
print(f"Saved SVG to {OUT_SVG}")

fig.savefig(OUT_PNG, dpi=300)
print(f"Saved PNG to {OUT_PNG}")
