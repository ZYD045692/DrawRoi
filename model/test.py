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
from utils.dataset_BIT import DatasetFromFolder
from utils.metric_tool import ConfuseMatrixMeter

def get_args():
    """
    解析命令行参数
    """
    parser = argparse.ArgumentParser(description="模型测试与评估")
    parser.add_argument("--model_save_path", type=str, required=True, help="模型权重和配置所在的文件夹路径 (例如 predict_weights/BIT)")
    parser.add_argument("--res_path", type=str, default=None, help="测试结果输出路径，默认为模型路径下的 res 文件夹")
    parser.add_argument("--split", type=str, default="test", help="用于测试的数据集划分 (train, val, test)")
    parser.add_argument("--device", type=str, default=None, help="运行设备 (cuda 或 cpu)")
    parser.add_argument("--data_root", type=str, default=None, help="数据集根目录 (优先于 config.yaml 中的 data 字段)")
    return parser.parse_args()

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
    
    # 4. 准备数据 (与训练一致的 DatasetFromFolder，含 [-1,1] 归一化)
    data_root = args.data_root or r"D:\Desktop\CAU"
    print(f"加载数据 split: {args.split}, data_root: {data_root}")
    dataset = DatasetFromFolder(f'{data_root}/{args.split}', 'a2b', img_size, b_dim=3, label_use=True)
    dataloader = DataLoader(dataset, batch_size=1, shuffle=False, num_workers=0)
    
    # 5. 设置结果保存路径
    res_path = args.res_path if args.res_path else os.path.join(args.model_save_path, "res")
    os.makedirs(res_path, exist_ok=True)
    # 6. 推理与评估
    running_metric = ConfuseMatrixMeter(n_class=2)
    print("开始推理...")
    
    with torch.no_grad():
        for idx, batch in enumerate(tqdm(dataloader, desc="Testing")):
            a, b, label = batch
            a = a.to(device, dtype=torch.float)
            b = b.to(device, dtype=torch.float)
            label = label.to(device)
            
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
    # 7. 计算并输出最终指标
    scores = running_metric.get_scores()
    print("\n--- 测试评估指标 ---")
    metrics_display = [
        ("Acc", "OA"),
        ("Precision", "precision"),
        ("Recall", "recall"),
        ("F1", "F1"),
        ("IoU", "IoU"),
    ]
    for disp_name, key in metrics_display:
        val = scores[key] * 100
        print(f"{disp_name}（%）: {val:.2f}")

    # 保存指标到文件
    metrics_file = os.path.join(res_path, "test_metrics.txt")
    with open(metrics_file, 'w', encoding='utf-8') as f:
        f.write("Test Evaluation Metrics\n")
        f.write("========================\n")
        for disp_name, key in metrics_display:
            val = scores[key] * 100
            f.write(f"{disp_name}（%）: {val:.2f}\n")
    
    print(f"\n结果已保存至: {res_path}")

if __name__ == "__main__":
    main()
