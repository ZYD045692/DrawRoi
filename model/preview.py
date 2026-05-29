#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
推理预览脚本
对指定数据文件夹进行推理，生成 TP/TN/FP/FN 彩色可视化图
  TP(正确检测) → 白色   FP(误检) → 红色
  TN(正确未变) → 黑色   FN(漏检) → 绿色
"""

import os
import torch
import numpy as np
import yaml
import argparse
from PIL import Image
from tqdm import tqdm
import torchvision.transforms.functional as TF
from models.model import ModelFactory


def get_args():
    parser = argparse.ArgumentParser(description="推理预览与可视化")
    parser.add_argument("--data_path", type=str, required=True,
                        help="数据文件夹路径，需包含 A/ B/ label/ 三个子目录（如 D:/Desktop/CAU/train）")
    parser.add_argument("--model_save_path", type=str, required=True,
                        help="模型权重文件夹路径（如 weights/model_1）")
    parser.add_argument("--name", type=str, default=None,
                        help="图片文件名（不含路径，如 10007.png），不传则跑全部")
    parser.add_argument("--device", type=str, default=None,
                        help="运行设备 (cuda / cpu)")
    parser.add_argument("--output_dir", type=str, default="pictures",
                        help="输出图片目录")
    return parser.parse_args()


def load_and_preprocess(img_path, img_size):
    """加载图像并做与训练一致的 [-1,1] 归一化"""
    img = Image.open(img_path).convert('RGB')
    img = img.resize(img_size)
    img = TF.to_tensor(img)
    img = TF.normalize(img, [0.5] * 3, [0.5] * 3)
    return img.unsqueeze(0)  # [1, C, H, W]


def load_label(label_path, img_size):
    """加载标签，> 0 为变化类"""
    label = Image.open(label_path).convert('L')
    label = label.resize(img_size)
    label = np.array(label)
    return (label > 0).astype(np.int64)


def colorize_result(pred, gt):
    """生成 TP/TN/FP/FN 彩色图（纯色，与 notebook 方法一致）"""
    h, w = pred.shape
    color_map = np.zeros((h, w, 3), dtype=np.uint8)
    tp = (pred == 1) & (gt == 1)
    tn = (pred == 0) & (gt == 0)
    fp = (pred == 1) & (gt == 0)
    fn = (pred == 0) & (gt == 1)
    color_map[tp] = [255, 255, 255]  # 白色：正确检测
    color_map[tn] = [0, 0, 0]        # 黑色：正确未变
    color_map[fp] = [255, 0, 0]      # 红色：误检
    color_map[fn] = [0, 255, 0]      # 绿色：漏检
    return color_map


def main():
    args = get_args()
    device = args.device or ('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"使用设备: {device}")

    # 加载配置
    config_path = os.path.join(args.model_save_path, "config.yaml")
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    model_name = config.get('model', 'BIT')
    img_size = config.get('image_size', (256, 256))
    if isinstance(img_size, int):
        img_size = (img_size, img_size)

    # 加载模型
    print(f"模型: {model_name}")
    model = ModelFactory.prepare_model(model_name)
    weight_path = os.path.join(args.model_save_path, "best.pt")
    state_dict = torch.load(weight_path, map_location=device)
    # 兼容 bia → bgm 旧权重
    if any(k.startswith('bia.') for k in state_dict):
        state_dict = {k.replace('bia.', 'bgm.', 1): v for k, v in state_dict.items()}
    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()

    # 检查数据目录
    a_dir = os.path.join(args.data_path, 'A')
    b_dir = os.path.join(args.data_path, 'B')
    label_dir = os.path.join(args.data_path, 'label')
    for d in [a_dir, b_dir, label_dir]:
        if not os.path.isdir(d):
            raise FileNotFoundError(f"找不到目录: {d}")

    # 确定要处理的文件列表
    if args.name:
        filenames = [args.name]
        for d, label in [(a_dir, 'A'), (b_dir, 'B'), (label_dir, 'label')]:
            path = os.path.join(d, args.name)
            if not os.path.exists(path):
                raise FileNotFoundError(f"{label}/ 下找不到: {path}")
        print(f"单张图片: {args.name}")
    else:
        filenames = sorted([f for f in os.listdir(a_dir)
                            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.tif'))])
        print(f"共 {len(filenames)} 张图片")

    os.makedirs(args.output_dir, exist_ok=True)

    with torch.no_grad():
        for fname in tqdm(filenames, desc="Processing"):
            a_img = load_and_preprocess(os.path.join(a_dir, fname), img_size).to(device)
            b_img = load_and_preprocess(os.path.join(b_dir, fname), img_size).to(device)
            gt = load_label(os.path.join(label_dir, fname), img_size)

            logits = model(a_img, b_img)
            if logits.shape[1] > 1:
                _, pred = torch.max(logits, 1)
            else:
                pred = (torch.sigmoid(logits) > 0.5).long()
            pred = pred.squeeze(0).cpu().numpy()

            result = colorize_result(pred, gt)

            out_name = fname
            Image.fromarray(result).save(os.path.join(args.output_dir, out_name))
            if args.name:
                print(f"已保存: {os.path.join(args.output_dir, out_name)}")

    print(f"结果已保存至: {args.output_dir}")


if __name__ == "__main__":
    main()
