#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
plot_lr.py — 学习率曲线可视化工具

用法:
    python plot_lr.py --config train_config/BIT1.yaml
    python plot_lr.py --config train_config/BIT1.yaml --steps_per_epoch 100 --save tmp/lr_curve.png

如果未指定 --steps_per_epoch，脚本会尝试自动加载数据集计算真实 batch 数量；
若数据集不可用，则回退到指定的默认值（默认 100）。
"""

import argparse
import os
import sys
import math

import matplotlib
matplotlib.use("Agg")          # 无头环境也能生成图像
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

# ── 保证能从项目根目录导入 ──────────────────────────────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from train import Config                        # 复用 train.py 的配置类
from models.model import ModelFactory           # 复用 ModelFactory（含 prepare_model / prepare_optimizer / prepare_scheduler）


# ══════════════════════════════════════════════════════════════
# 核心：模拟训练过程，与 train.py run_training() 完全对齐
# ══════════════════════════════════════════════════════════════

class _FakeDataLoader:
    """轻量伪 DataLoader，仅提供 __len__。"""
    def __init__(self, length: int):
        self._len = length

    def __len__(self):
        return self._len


def _try_get_real_steps(config) -> int | None:
    """
    尝试加载真实数据集，获取 train batch 数量。
    失败时返回 None（由调用方使用 fallback 值）。
    """
    try:
        from utils.dataset_BIT import DatasetFromFolder
        from torch.utils.data import DataLoader
        data_path = config.data
        train_set = DatasetFromFolder(
            data_path + '/train', 'a2b', image_size=(256, 256)
        )
        dl = DataLoader(
            train_set,
            batch_size=config.batch_size,
            shuffle=False,
            drop_last=False,
        )
        steps = len(dl)
        print(f"[plot_lr] 成功加载数据集，每 epoch 共 {steps} 个 batch。")
        return steps
    except Exception as e:
        print(f"[plot_lr] 无法加载数据集（{e}），使用 fallback steps_per_epoch。")
        return None


def simulate_lr(config, steps_per_epoch: int | None = None, fallback_steps: int = 100):
    """
    模拟完整训练过程，与 train.py run_training() 完全对齐：

      optimizer = ModelFactory.prepare_optimizer(model, config)          # L389
      scheduler = ModelFactory.prepare_scheduler(optimizer, config, dl)  # L392
      for epoch in range(config.epochs):
          ...
          ModelFactory.scheduler_step(scheduler, config, val_metric=val_loss)  # L415
          writer.add_scalar('Learning Rate', optimizer.param_groups[0]['lr'], epoch+1)  # L422

    返回 (epochs_list, lr_list, steps_per_epoch)
    """
    # 1. 确定 steps_per_epoch（用于给 prepare_scheduler 传 fake dataloader）
    if steps_per_epoch is None:
        steps_per_epoch = _try_get_real_steps(config) or fallback_steps
    print(f"[plot_lr] steps_per_epoch = {steps_per_epoch}")

    # 2. 创建真实模型 + 优化器（与 train.py L389 完全一致，含 bias/LayerNorm 参数分组）
    print(f"[plot_lr] 加载模型: {config.model}")
    model     = ModelFactory.prepare_model(config.model)
    optimizer = ModelFactory.prepare_optimizer(model, config)

    # 3. 创建调度器（与 train.py L392 完全一致）
    fake_dl   = _FakeDataLoader(steps_per_epoch)
    scheduler = ModelFactory.prepare_scheduler(optimizer, config, fake_dl)

    # 4. 按 epoch 循环，与 train.py run_training() 完全对齐
    epochs_list, lr_list = [], []

    for epoch in range(config.epochs):
        # 记录本 epoch 使用的 LR（对应 train.py L422 tensorboard 记录）
        epochs_list.append(epoch + 1)
        lr_list.append(optimizer.param_groups[0]['lr'])

        # 每 epoch 结束调一次 scheduler step（train.py L415）
        ModelFactory.scheduler_step(scheduler, config, val_metric=0.5)

    return epochs_list, lr_list, steps_per_epoch


# ══════════════════════════════════════════════════════════════
# 绘图
# ══════════════════════════════════════════════════════════════

def plot_lr_curve(
    config,
    epochs_list,
    lr_list,
    steps_per_epoch: int,
    save_path: str | None = None,
):
    """高颜值学习率曲线图，X 轴为 epoch（与 TensorBoard 一致）。"""

    epochs = config.epochs

    # ── 颜色方案 ──────────────────────────────────────────────
    BG       = "#0d1117"
    GRID     = "#21262d"
    LINE_CLR = "#58a6ff"
    ACCENT   = "#f78166"
    TEXT     = "#c9d1d9"
    MUTED    = "#8b949e"

    fig, ax = plt.subplots(figsize=(14, 6), facecolor=BG)
    ax.set_facecolor(BG)

    # ── 主曲线 ────────────────────────────────────────────────
    ax.plot(
        epochs_list, lr_list,
        color=LINE_CLR, linewidth=2.0, zorder=3, label="Learning Rate"
    )

    # ── 填充曲线下面积 ───────────────────────────────────────
    ax.fill_between(epochs_list, lr_list, alpha=0.15, color=LINE_CLR, zorder=2)

    # ── 主轴装饰 ──────────────────────────────────────────────
    sched_name = getattr(config, 'scheduler', 'CosineAnnealing') or 'None'
    opt_name   = getattr(config, 'optimizer',  'AdamW')
    title_str  = (
        f"Learning Rate Schedule  ·  {sched_name}  ({opt_name})\n"
        f"epochs={epochs}  |  base_lr={config.learning_rate}  |  "
        f"steps/epoch={steps_per_epoch}"
    )
    ax.set_title(title_str, color=TEXT, fontsize=12, pad=14, loc='left')
    ax.set_xlabel("Epoch", color=MUTED, fontsize=10)
    ax.set_ylabel("Learning Rate", color=MUTED, fontsize=10)
    ax.tick_params(colors=MUTED)
    ax.yaxis.set_major_formatter(mticker.ScalarFormatter(useMathText=True))
    ax.ticklabel_format(axis='y', style='sci', scilimits=(-4, 4))
    ax.yaxis.get_offset_text().set_color(MUTED)

    for spine in ax.spines.values():
        spine.set_edgecolor(GRID)
    ax.grid(True, color=GRID, linewidth=0.5, zorder=0)

    # ── 标注最大 / 最小 LR ───────────────────────────────────
    max_lr = max(lr_list)
    min_lr = min(lr_list)
    ax.axhline(max_lr, color=ACCENT, linewidth=0.8, linestyle=':', alpha=0.8)
    ax.axhline(min_lr, color=ACCENT, linewidth=0.8, linestyle=':', alpha=0.8)
    ax.text(
        epochs * 0.01, max_lr * 1.02,
        f"max={max_lr:.2e}", color=ACCENT, fontsize=8
    )
    ax.text(
        epochs * 0.01, min_lr * 0.6 if min_lr > 0 else min_lr - (max_lr * 0.05),
        f"min={min_lr:.2e}", color=ACCENT, fontsize=8
    )

    plt.tight_layout()

    # ── 保存 ─────────────────────────────────────────────────
    if save_path is None:
        os.makedirs(os.path.join(ROOT, 'tmp'), exist_ok=True)
        yaml_stem = os.path.splitext(
            os.path.basename(getattr(config, '_config_path', 'lr'))
        )[0]
        save_path = os.path.join(ROOT, 'tmp', f"lr_{yaml_stem}_{sched_name}.png")

    os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
    fig.savefig(save_path, dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close(fig)
    print(f"[plot_lr] 图像已保存至: {os.path.abspath(save_path)}")
    return save_path


# ══════════════════════════════════════════════════════════════
# 入口
# ══════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="可视化 YAML 配置中定义的学习率调度曲线",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python plot_lr.py --config train_config/BIT1.yaml
  python plot_lr.py --config train_config/BIT.yaml --steps_per_epoch 80
  python plot_lr.py --config train_config/BIT1.yaml --save tmp/my_lr.png
""",
    )
    parser.add_argument(
        "--config", "-c",
        type=str,
        required=True,
        help="YAML 训练配置文件路径，例如 train_config/BIT1.yaml",
    )
    parser.add_argument(
        "--steps_per_epoch", "-s",
        type=int,
        default=None,
        help="手动指定每个 epoch 的 batch 数（不填则自动推断，无法推断时默认 100）",
    )
    parser.add_argument(
        "--fallback_steps", "-f",
        type=int,
        default=100,
        help="当无法自动推断 steps_per_epoch 时使用的回退值（默认 100）",
    )
    parser.add_argument(
        "--save", "-o",
        type=str,
        default=None,
        help="输出图像路径（默认 tmp/lr_<yaml>_<scheduler>.png）",
    )
    args = parser.parse_args()

    # 解析配置
    config_path = args.config
    print(f"[plot_lr] 加载配置: {config_path}")
    config = Config(config_path)
    config._config_path = config_path   # 传给绘图函数用于命名

    # 模拟 LR
    epochs_list, lr_list, steps_per_epoch = simulate_lr(
        config,
        steps_per_epoch=args.steps_per_epoch,
        fallback_steps=args.fallback_steps,
    )

    # 绘图并保存
    plot_lr_curve(config, epochs_list, lr_list, steps_per_epoch, save_path=args.save)


if __name__ == "__main__":
    main()
