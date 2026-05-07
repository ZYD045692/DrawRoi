#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自动化训练工作流脚本 (YAML 驱动)
可以读取一个包含任务列表的 YAML，或者扫描目录
"""

import os
import subprocess
import logging
import time
import sys
from datetime import datetime
import argparse
import yaml

# 配置日志
def setup_logging():
    """
    配置并初始化日志记录系统。
    
    创建 logs 目录并生成带有当前时间戳的日志文件。日志将同时输出到文件和控制台。
    
    返回:
        str: 日志文件的完整路径。
    """
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"workflow_{timestamp}.log")
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return log_file

def load_jobs_from_yaml(yaml_path):
    """
    从指定的 YAML 配置文件中加载训练任务列表。
    
    参数:
        yaml_path (str): YAML 配置文件的路径。
        
    返回:
        list: 包含训练配置文件路径的列表，如果加载失败则返回 None。
        
    使用示例:
        jobs = load_jobs_from_yaml("workflow.yaml")
    """
    if not os.path.exists(yaml_path):
        return None
    
    with open(yaml_path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)
    
    # 兼容多种格式: 列表或带有 'jobs'/'configs' 键的字典
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get('jobs') or data.get('configs') or data.get('tasks')
    return None

def run_workflow(config_source, train_script="train.py", is_dir=True):
    """
    执行自动化训练工作流的主控函数。
    
    按顺序启动所有指定的训练任务。支持从目录扫描或从特定配置文件读取任务清单。
    符合 uv.md 规范，内部使用 'uv run python' 调用训练脚本。
    
    参数:
        config_source (str): YAML 任务列表文件路径或包含配置文件的目录路径。
        train_script (str): 训练脚本的文件名，默认为 "train.py"。
        is_dir (bool): 标识 config_source 是否为一个目录。
        
    返回:
        None
    """
    setup_logging()
    logging.info("=" * 50)
    logging.info("开始自动化训练工作流")
    logging.info(f"配置来源: {config_source}")
    logging.info("=" * 50)

    yaml_files = []

    if not is_dir and config_source.endswith(('.yaml', '.yml')):
        # 从 YAML 列表文件加载
        logging.info(f"正在从 YAML 文件加载任务列表...")
        jobs = load_jobs_from_yaml(config_source)
        if jobs:
            yaml_files = jobs
        else:
            logging.error(f"未能从 {config_source} 加载任务列表，请检查格式 (应为列表或包含 'configs' 的字典)")
            return
    else:
        # 扫描目录
        if not os.path.exists(config_source):
            logging.error(f"错误: 目录 {config_source} 不存在")
            return
        
        logging.info(f"正在扫描目录 {config_source} 中的 YAML 文件...")
        yaml_files = [os.path.join(config_source, f) for f in os.listdir(config_source) if f.endswith(('.yaml', '.yml'))]
        yaml_files.sort()

    if not yaml_files:
        logging.warning(f"由于没有找到有效的训练配置，工作流终止")
        return

    logging.info(f"队列中共有 {len(yaml_files)} 个任务")

    results = []

    for i, config_path in enumerate(yaml_files):
        yaml_name = os.path.basename(config_path)
        logging.info("-" * 50)
        logging.info(f"任务 {i+1}/{len(yaml_files)}: 正在处理 {yaml_name}")
        logging.info(f"完整路径: {config_path}")
        
        if not os.path.exists(config_path):
            logging.error(f"跳过: 找不到配置文件 {config_path}")
            results.append((yaml_name, "找不到文件", "0s"))
            continue

        start_time = time.time()
        
        try:
            # 严格遵循 uv.md 规范：使用 uv run python 运行文件
            # 这种方式能够自动处理虚拟环境和依赖关系
            cmd = ["uv", "run", "python", train_script, "--config", config_path]
            logging.info(f"执行子进程 (uv run): {' '.join(cmd)}")
            
            # 使用 subprocess.run，不抛出 check 异常以便继续下一个
            process = subprocess.run(cmd, check=False)
            
            end_time = time.time()
            duration = end_time - start_time
            
            if process.returncode == 0:
                logging.info(f"完成 {yaml_name}: 状态 [成功], 耗时: {duration:.2f}s")
                results.append((yaml_name, "成功", f"{duration:.2f}s"))
            else:
                logging.error(f"完成 {yaml_name}: 状态 [失败], 返回码: {process.returncode}, 耗时: {duration:.2f}s")
                results.append((yaml_name, "失败", f"{duration:.2f}s"))
                
        except Exception as e:
            end_time = time.time()
            duration = end_time - start_time
            logging.error(f"处理 {yaml_name} 时发生系统异常: {str(e)}")
            results.append((yaml_name, "异常", f"{duration:.2f}s"))

    # 打印最终报告
    logging.info("=" * 50)
    logging.info("全部训练任务完成 - 汇总报告")
    logging.info("-" * 50)
    logging.info(f"{'配置文件':<30} | {'状态':<15} | {'耗时':<10}")
    logging.info("-" * 50)
    for res in results:
        logging.info(f"{res[0]:<30} | {res[1]:<15} | {res[2]:<10}")
    logging.info("=" * 50)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="训练工作流控制脚本 (支持 YAML 任务列表)")
    parser.add_argument("--config", type=str, default="train_config", help="YAML 任务列表文件路径 或 包含 YAML 配置的目录")
    parser.add_argument("--script", type=str, default="train.py", help="训练脚本路径")
    args = parser.parse_args()
    
    # 判断是目录还是文件
    is_dir = os.path.isdir(args.config)
    run_workflow(args.config, args.script, is_dir=is_dir)
