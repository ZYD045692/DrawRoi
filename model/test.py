#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
模型测试与评估脚本
用于加载训练好的权重并对测试集进行推理和指标评估
"""

import os
import torch
import numpy as np
import yaml
import argparse
from tqdm import tqdm
from PIL import Image
from torch.utils.data import DataLoader
from models.model import ModelFactory
from utils.dataloader import CDDataset
from utils.metric_tool import ConfuseMatrixMeter
import matplotlib.pyplot as plt

def get_args():
    """
    解析命令行参数
    """
    parser = argparse.ArgumentParser(description="模型测试与评估")
    parser.add_argument("--model_save_path", type=str, required=True, help="模型权重和配置所在的文件夹路径 (例如 predict_weights/BIT)")
    parser.add_argument("--res_path", type=str, default=None, help="测试结果输出路径，默认为模型路径下的 res 文件夹")
    parser.add_argument("--split", type=str, default="test", help="用于测试的数据集划分 (train, val, test)")
    parser.add_argument("--device", type=str, default=None, help="运行设备 (cuda 或 cpu)")
    parser.add_argument("--data_root", type=str, default="./data", help="数据集根目录")
    return parser.parse_args()

def save_visual_results(a_img, b_img, label, pred, save_path, name):
    """
    保存可视化对比结果
    a_img, b_img: [C, H, W] tensor
    label, pred: [C, H, W] or [H, W] ndarray
    """
    # 转换为 ndarray 并调整维度
    a_img = a_img.permute(1, 2, 0).cpu().numpy()
    b_img = b_img.permute(1, 2, 0).cpu().numpy()
    
    # 确保标签和预测图是 2D 的 (去掉单通道维度)
    if label.ndim == 3 and label.shape[0] == 1:
        label = label[0]
    if pred.ndim == 3 and pred.shape[0] == 1:
        pred = pred[0]
    
    # 归一化以用于显示 (假设输入是经过归一化的)
    # 如果 dataloader 只是简单的 ToTensor，这里可能需要反归一化
    a_img = (a_img * 255).clip(0, 255).astype(np.uint8)
    b_img = (b_img * 255).clip(0, 255).astype(np.uint8)
    
    fig, axes = plt.subplots(1, 4, figsize=(20, 5))
    axes[0].imshow(a_img)
    axes[0].set_title("Time A")
    axes[0].axis('off')
    
    axes[1].imshow(b_img)
    axes[1].set_title("Time B")
    axes[1].axis('off')
    
    axes[2].imshow(label, cmap='gray')
    axes[2].set_title("Ground Truth")
    axes[2].axis('off')
    
    axes[3].imshow(pred, cmap='gray')
    axes[3].set_title("Prediction")
    axes[3].axis('off')
    
    plt.tight_layout()
    plt.savefig(os.path.join(save_path, f"{name}_compare.png"))
    plt.close()

def main():
    # 获取参数
    args = get_args()
    
    # 设置设备
    device = args.device if args.device else ('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"使用设备: {device}")
    
    # 1. 加载配置
    config_path = os.path.join(args.model_save_path, "config.yaml")
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"在 {args.model_save_path} 下找不到 config.yaml")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    model_name = config.get('model', 'SimpleCDNet')
    img_size = config.get('image_size', (256, 256))
    if isinstance(img_size, int):
        img_size = (img_size, img_size)
    
    # 2. 初始化模型
    print(f"初始化模型: {model_name}")
    model = ModelFactory.prepare_model(model_name)
    
    # 3. 加载权重
    weight_path = os.path.join(args.model_save_path, "best.pt")
    if not os.path.exists(weight_path):
        # 尝试查找其他可能得权重名，如 model.pt 或 final.pt
        potential_weights = ["final.pt", "model.pt"]
        for pw in potential_weights:
            temp_path = os.path.join(args.model_save_path, pw)
            if os.path.exists(temp_path):
                weight_path = temp_path
                break
        else:
             raise FileNotFoundError(f"在 {args.model_save_path} 下找不到最佳权重 best.pt")
    
    print(f"加载权重: {weight_path}")
    model.load_state_dict(torch.load(weight_path, map_location=device))
    model.to(device)
    model.eval()
    
    # 4. 准备数据
    print(f"加载数据 split: {args.split}")
    dataset = CDDataset(root_dir=args.data_root, split=args.split, img_size=img_size, is_train=False)
    dataloader = DataLoader(dataset, batch_size=1, shuffle=False, num_workers=0)
    
    # 5. 设置结果保存路径
    res_path = args.res_path if args.res_path else os.path.join(args.model_save_path, "res")
    os.makedirs(res_path, exist_ok=True)
    visual_path = os.path.join(res_path, "visual")
    os.makedirs(visual_path, exist_ok=True)
    
    # 6. 推理与评估
    running_metric = ConfuseMatrixMeter(n_class=2)
    print("开始推理...")
    
    with torch.no_grad():
        for batch in tqdm(dataloader, desc="Testing"):
            a = batch['A'].to(device, dtype=torch.float)
            b = batch['B'].to(device, dtype=torch.float)
            label = batch['L'].to(device)
            names = batch['name']
            
            # 前向预测
            logits = model(a, b)
            
            # 后处理：如果输出是单通道可以通过 sigmoid + threshold，
            # 如果是双通道分类可以用 argmax
            if logits.shape[1] > 1:
                _, pred = torch.max(logits, 1)
            else:
                pred = (torch.sigmoid(logits) > 0.5).long()
            
            # 更新指标
            running_metric.update_cm(
                pr=pred.detach().cpu().numpy(),
                gt=label.detach().cpu().numpy()
            )
            
            # 保存第一个批次的前几个可视化图像 (由于 batch_size=1，这里每个都存)
            # 为了防止存太多，可以限制数量
            if len(os.listdir(visual_path)) < 20:
                save_visual_results(
                    batch['A'][0], batch['B'][0], 
                    label[0].cpu().numpy(), 
                    pred[0].cpu().numpy(), 
                    visual_path, names[0]
                )
    
    # 7. 计算并输出最终指标
    scores = running_metric.get_scores()
    print("\n--- 测试评估指标 ---")
    for k, v in scores.items():
        print(f"{k}: {v:.4f}")
    
    # 保存指标到文件
    metrics_file = os.path.join(res_path, "test_metrics.txt")
    with open(metrics_file, 'w', encoding='utf-8') as f:
        f.write("Test Evaluation Metrics\n")
        f.write("========================\n")
        for k, v in scores.items():
            f.write(f"{k}: {v:.4f}\n")
    
    print(f"\n结果已保存至: {res_path}")

if __name__ == "__main__":
    main()
