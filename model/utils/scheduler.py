#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自定义学习率调度器模块
提供一系列支持预热(Warmup)的调度算法
"""

import math
import torch
from torch.optim.lr_scheduler import _LRScheduler

class WarmupCosineAnnealingLR(_LRScheduler):
    """
    带预热的余弦退火学习率调度器。
    
    在预热阶段学习率线性增加，随后进入余弦退火阶段。
    
    参数:
        optimizer (Optimizer): 优化器对象。
        T_max (int): 余弦阶段的总步数。
        warmup_steps (int): 预热阶段的步数。
        eta_min (float): 最小学习率，默认为 0。
        last_epoch (int): 上一个 epoch 的索引，默认为 -1。
        
    使用示例:
        scheduler = WarmupCosineAnnealingLR(optimizer, T_max=100, warmup_steps=10)
    """
    def __init__(self, optimizer, T_max, warmup_steps=0, eta_min=0, last_epoch=-1):
        self.T_max = T_max
        self.warmup_steps = warmup_steps
        self.eta_min = eta_min
        super(WarmupCosineAnnealingLR, self).__init__(optimizer, last_epoch)

    def get_lr(self):
        """
        计算当前步数的学习率。
        """
        if self.last_epoch < self.warmup_steps:
            # 预热阶段: 线性增长
            return [base_lr * (self.last_epoch + 1) / self.warmup_steps for base_lr in self.base_lrs]
        else:
            # 余弦退火阶段
            curr_step = self.last_epoch - self.warmup_steps
            T_max = self.T_max - self.warmup_steps
            if curr_step >= T_max:
                return [self.eta_min for _ in self.base_lrs]
            
            return [self.eta_min + (base_lr - self.eta_min) *
                    (1 + math.cos(math.pi * curr_step / T_max)) / 2
                    for base_lr in self.base_lrs]

class PolyLR(_LRScheduler):
    """
    多项式学习率调度器 (Poly Learning Rate Decay)。
    
    学习率按照 (1 - curr_step / T_max) ** power 进行衰减。
    
    参数:
        optimizer (Optimizer): 优化器对象。
        T_max (int): 总训练步数。
        warmup_steps (int): 预热阶段的步数。
        power (float): 多项式的幂，默认为 0.9。
        last_epoch (int): 上一个 epoch 的索引，默认为 -1。
        
    使用示例:
        scheduler = PolyLR(optimizer, T_max=1000, power=0.9)
    """
    def __init__(self, optimizer, T_max, warmup_steps=0, power=0.9, last_epoch=-1):
        self.T_max = T_max
        self.warmup_steps = warmup_steps
        self.power = power
        super(PolyLR, self).__init__(optimizer, last_epoch)

    def get_lr(self):
        """
        计算并返回当前的学习率。
        """
        if self.last_epoch < self.warmup_steps:
            # 预热阶段: 线性增长
            return [base_lr * (self.last_epoch + 1) / self.warmup_steps for base_lr in self.base_lrs]
        else:
            # 多项式衰减阶段
            curr_step = self.last_epoch - self.warmup_steps
            T_max = self.T_max - self.warmup_steps
            factor = (1 - curr_step / T_max) ** self.power
            return [base_lr * factor for base_lr in self.base_lrs]
