#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
学习率策略管理模块
主要负责调度器的统一创建和高级调度逻辑
"""

import torch
from .scheduler import WarmupCosineAnnealingLR, PolyLR

def get_scheduler(optimizer, config):
    """
    根据配置对象创建对应的学习率调度器工厂。
    
    参数:
        optimizer (Optimizer): 已初始化的优化器。
        config (object): 包含调度器参数的配置对象。
        
    返回:
        lr_scheduler: 对应的 PyTorch 学习率调度器实例。
        
    支持类型:
        - "cosine": 带预热的余弦退火
        - "poly": 多项式衰减
        - "step": 步伐衰减 (StepLR)
    """
    scheduler_type = getattr(config, 'scheduler_type', 'cosine').lower()
    warmup_steps = getattr(config, 'warmup_steps', 0)
    epochs = getattr(config, 'epochs', 30)
    
    if scheduler_type == 'cosine':
        return WarmupCosineAnnealingLR(
            optimizer, 
            T_max=epochs, 
            warmup_steps=warmup_steps,
            eta_min=getattr(config, 'learning_rate', 1e-2) / 10
        )
    
    elif scheduler_type == 'poly':
        return PolyLR(
            optimizer, 
            T_max=epochs, 
            warmup_steps=warmup_steps,
            power=getattr(config, 'poly_power', 0.9)
        )
        
    elif scheduler_type == 'step':
        return torch.optim.lr_scheduler.StepLR(
            optimizer, 
            step_size=getattr(config, 'step_size', 10),
            gamma=getattr(config, 'gamma', 0.1)
        )
    
    else:
        # 默认回退到余弦退火
        return torch.optim.lr_scheduler.CosineAnnealingLR(
            optimizer, 
            T_max=epochs
        )

def set_lr(optimizer, lr):
    """
    手动设置优化器的全局学习率。
    
    参数:
        optimizer (Optimizer): 优化器对象。
        lr (float): 目标学习率。
    """
    for param_group in optimizer.param_groups:
        param_group['lr'] = lr
