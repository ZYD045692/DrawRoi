#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
训练脚本
"""

# 导入必要的库
from utils.losses import Bce_DiceLoss
import torch
import torch.nn as nn
import time
import numpy as np
import random
import os
import logging
from torch.utils.data import DataLoader
import pandas as pd
from utils.metric_tool import ConfuseMatrixMeter
from tqdm import tqdm
from utils.tools import get_gpu_info
from models.model import ModelFactory
import yaml
import shutil
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
# 尝试导入TensorBoard，失败则跳过
writer = None
try:
    from torch.utils.tensorboard import SummaryWriter
    has_tensorboard = True
except ImportError:
    has_tensorboard = False
    print("TensorBoard无法导入，将跳过可视化功能")


class Config():
    """
    训练配置类
    定义训练过程中使用的所有参数
    """
    def __init__(self, config_path):
        self.load_config(config_path)

    def load_config(self, config_path):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model_save_dir = 'weights'
        self.tensorboard_dir = 'tensorboard'
        self.early_stop = 5
        self.random_seed = 42
        self.batch_size = 128
        self.val_batch_size = 128
        self.epochs = 20
        self.learning_rate = 1e-2
        self.l2_weight_decay = 0.05
        self.model = "BIT"
        self.model_save_path = None
        # 优化器与调度器（可在 YAML 中覆盖）
        self.optimizer = "AdamW"           # 可选: AdamW / Adam / SGD / RAdam
        self.scheduler = "CosineAnnealing" # 可选: CosineAnnealing / CosineWarmRestarts / StepLR / ReduceLROnPlateau / Poly / null(不使用)
        # ── CosineAnnealing / CosineWarmRestarts 共用 ──
        self.scheduler_eta_min = None      # 最低学习率，None 表示使用 lr/10
        # ── CosineAnnealing ──
        self.scheduler_T_max   = None      # 余弦半周期步数，None 表示 = len(train_dataloader)
        # ── CosineWarmRestarts ──
        self.scheduler_T_0     = None      # 第一个重启周期步数，None 表示 = len(train_dataloader)
        self.scheduler_T_mult  = 2         # 每次重启后周期倍数
        # ── StepLR / ReduceLROnPlateau 共用 ──
        self.scheduler_gamma   = 0.5       # 学习率衰减系数
        # ── StepLR ──
        self.scheduler_step_size = 10      # 每 N epoch 衰减一次
        # ── ReduceLROnPlateau ──
        self.scheduler_patience  = 3       # 容忍不改善的 epoch 数
        self.scheduler_min_lr    = None    # 最低学习率，None 表示使用 lr/100
        # ── Poly ──
        self.scheduler_power       = 0.9   # 多项式幂次
        self.scheduler_total_steps = None  # 总步数，None 表示 epochs × len(train_dataloader)

        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            print(config)
            
        # 更新所有配置
        self.__dict__.update(config)


    def __iter__(self):
        """
        使配置类可迭代，便于保存配置信息
        """
        return iter(vars(self).items())


def set_random_seed(seed):
    """
    设置随机种子，确保实验可复现
    
    参数：
        seed: 随机种子值
    """
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True


def prepare_dataloader(config,direction="a2b", image_size=(256, 256)):
    """
    准备数据加载器
    
    参数：
        direction: 数据方向
        image_size: 图像大小
    
    返回：
        train_dataloader: 训练数据加载器
        val_dataloader: 验证数据加载器
    """
    # from utils.dataloader import CDDataset
    
    # # 创建数据集
    # train_set = CDDataset(root_dir=r'./data', split='train', img_size=image_size, is_train=True)
    # val_set = CDDataset(root_dir=r'./data', split='val', img_size=image_size, is_train=False)
    # test_set = CDDataset(root_dir=r'./data', split='test', img_size=image_size, is_train=False)
    
    # # 限制训练集为前100条样本，验证集为前100条样本
    # from torch.utils.data import Subset
    # train_set = Subset(train_set, range(100))
    # val_set = Subset(val_set, range(100))
    # test_set = Subset(test_set, range(100))
    
    # 创建数据加载器
    # train_dataloader = DataLoader(
    #     dataset=train_set, 
    #     batch_size=config.batch_size, 
    #     shuffle=True,
    #     drop_last=False
    # )
    
    # val_dataloader = DataLoader(
    #     dataset=val_set, 
    #     batch_size=config.val_batch_size, 
    #     shuffle=False,
    #     drop_last=False
    # )
    
    # test_dataloader = DataLoader(
    #     dataset=test_set, 
    #     batch_size=config.val_batch_size, 
    #     shuffle=False,
    #     drop_last=False
    # )
    
    # return train_dataloader, val_dataloader, test_dataloader

    from utils.dataset_BIT import DatasetFromFolder

    data_path = config.data

   # 创建数据集
    train_set = DatasetFromFolder(data_path+'/train', direction,image_size = (256,256))
    val_set = DatasetFromFolder(data_path+'/val', direction,image_size = (256,256))
    test_set = DatasetFromFolder(data_path+'/test', direction,image_size = (256,256))

    from torch.utils.data import Subset

    # # 只取前 100 个样本
    # train_set = Subset(train_set, range(100))  # 训练集保留前100
    # val_set = Subset(val_set, range(100))     # 验证集保留前100
    
    train_dataloader = DataLoader(dataset=train_set, batch_size=config.batch_size, shuffle=True,
                                      drop_last=False)
    val_dataloader = DataLoader(dataset=val_set, batch_size=config.val_batch_size, shuffle=False,
                                        drop_last=False)
    test_dataloader = DataLoader(dataset=test_set, batch_size=config.val_batch_size, shuffle=False,
                                        drop_last=False)

    return train_dataloader, val_dataloader, test_dataloader
    


def train(model, config: Config, train_dataloader: DataLoader, loss_func, optimizer, scheduler, epoch):
    """
    训练一个epoch
    
    参数：
        model: 训练的模型
        config: 配置对象
        train_dataloader: 训练数据加载器
        loss_func: 损失函数
        optimizer: 优化器
        scheduler: 学习率调度器
        epoch: 当前轮数
    
    返回：
        train_loss: 平均训练损失
    """
    logging.info("-------- Training --------")
    print("-------- Training --------")
    
    # 设置模型为训练模式
    # model.train()
    # model.resnet.eval() 
    
    pbar = tqdm(total=len(train_dataloader), desc="Training progress")
    train_loss = 0
    
    for iter_id, batch in enumerate(train_dataloader):
        # 加载数据并转换设备
        a,b,label = batch
        a = a.to(config.device, dtype=torch.float)
        b = b.to(config.device, dtype=torch.float)
        label = label.to(config.device)

        # 前向传播
        logits = model(a, b)
        
        # 计算损失
        loss = loss_func(logits, label, dice_weight=0.5, bce_weight=0.5)
        train_loss += loss.item()
        
        # 反向传播和优化
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        # 获取GPU信息
        allocated_memory, total_memory = get_gpu_info()
        
        # 更新进度条
        pbar.set_description(
            f"Epoch {epoch+1}/{config.epochs}  "
            f"GPU = {allocated_memory:.2f} / {total_memory:.2f}  "
            f"loss = {train_loss/(iter_id+1):.4f}"
        )
        pbar.update(1)
    
    pbar.close()
    
    # 计算平均损失
    train_loss /= len(train_dataloader)
    
    return train_loss


def valid(model, config: Config, val_dataloader: DataLoader, loss_func, epoch):
    """
    验证一个epoch
    
    参数：
        model: 验证的模型
        config: 配置对象
        val_dataloader: 验证数据加载器
        loss_func: 损失函数
        epoch: 当前轮数
    
    返回：
        val_loss: 平均验证损失
        val_IoU: 验证集IoU
    """
    logging.info("-------- Valing --------")
    print("-------- Valing --------")
    
    # 设置模型为验证模式
    model.eval()
    
    with torch.no_grad():
        val_loss = 0
        running_metric = ConfuseMatrixMeter(n_class=2)
        pbar = tqdm(total=len(val_dataloader), desc="Validing progress")
        
        for iter_id, batch in enumerate(val_dataloader):
            # 加载数据并转换设备
            a,b,label = batch
            a = a.to(config.device, dtype=torch.float)
            b = b.to(config.device, dtype=torch.float)
            label = label.to(config.device)

            # 前向传播
            logits= model(a, b)
            
            # 计算损失
            loss = loss_func(logits, label, dice_weight=0.5, bce_weight=0.5)
            val_loss += loss.item()

            # 计算评估指标
            _, logits_cls = torch.max(logits, 1)
            running_metric.update_cm(
                pr=logits_cls.detach().cpu().numpy(), 
                gt=label.detach().cpu().numpy()
            )

            val_IoU = running_metric.get_scores()['IoU']

            # 更新进度条
            pbar.set_description(
                f"Epoch {epoch+1}/{config.epochs}  "
                f"loss = {val_loss/(iter_id+1):.4f}  "
                f"IoU = {val_IoU:.4f}"
            )
            pbar.update(1)
        
        pbar.close()
    
    # 计算平均损失
    val_loss /= len(val_dataloader)
    
    return val_loss, val_IoU
def test(model, config: Config, test_dataloader: DataLoader, loss_func):
    """
    参数：
        model: 测试的模型
        config: 配置对象
        test_dataloader: 测试数据加载器
        loss_func: 损失函数
    
    返回：
        test_loss: 平均测试损失
        test_IoU: 测试集IoU
    """
    logging.info("-------- Testing --------")
    print("-------- Testing --------")
    
    # 设置模型为测试模式
    model.eval()
    
    with torch.no_grad():
        test_loss = 0
        running_metric = ConfuseMatrixMeter(n_class=2)
        pbar = tqdm(total=len(test_dataloader), desc="Testing progress")
        
        for iter_id, batch in enumerate(test_dataloader):           
            # 加载数据并转换设备
            a,b,label = batch
            a = a.to(config.device, dtype=torch.float)
            b = b.to(config.device, dtype=torch.float)
            label = label.to(config.device)

            # 前向传播
            logits= model(a, b)
            
            # 计算损失
            loss = loss_func(logits, label, dice_weight=0.5, bce_weight=0.5)
            test_loss += loss.item()

            # 计算评估指标
            _, logits_cls = torch.max(logits, 1)
            running_metric.update_cm(
                pr=logits_cls.detach().cpu().numpy(), 
                gt=label.detach().cpu().numpy()
            )

            test_IoU = running_metric.get_scores()['IoU']

            # 更新进度条
            pbar.set_description(
                f"loss = {test_loss/(iter_id+1):.4f}  "
                f"IoU = {test_IoU:.4f}"
            )
            pbar.update(1)
        
        pbar.close()
    
    # 计算平均损失
    test_loss /= len(test_dataloader)
    
    return test_loss, test_IoU


def run_training(model, config: Config, train_dataloader: DataLoader, val_dataloader: DataLoader,test_dataloader: DataLoader, loss_func):
    """
    运行训练过程
    
    参数：
        model: 训练的模型
        config: 配置对象
        train_dataloader: 训练数据加载器
        val_dataloader: 验证数据加载器
        loss_func: 损失函数
    """

    
    # # 创建TensorBoard SummaryWriter（如果可用）
    if has_tensorboard:
        writer = SummaryWriter(log_dir=os.path.join(config.tensorboard_dir, config.model))
        print("TensorBoard已启用，日志将保存到:", os.path.join(config.tensorboard_dir, config.model))
    
    # 创建优化器（bias/LayerNorm 不施加 L2 正则化）
    optimizer = ModelFactory.prepare_optimizer(model, config)

    # 创建学习率调度器（T_max 与每个 epoch 的 batch 数对齐）
    scheduler = ModelFactory.prepare_scheduler(optimizer, config, train_dataloader)
    
    # 初始化训练历史记录
    best_IoU = -1
    best_epoch = -1
    train_losses = []
    val_IoUs = []
    val_losses = []
    train_durations = []
    val_durations = []
    early_stop = config.early_stop

    for epoch in range(config.epochs):
        # 训练一个epoch
        train_start_time = time.time()
        train_loss = train(model, config, train_dataloader, loss_func, optimizer, scheduler, epoch)
        train_end_time = time.time()
        train_duration = (train_end_time - train_start_time) / 60  # 转换为分钟
        
        # 验证一个epoch
        val_start_time = time.time()
        val_loss, val_IoU = valid(model, config, val_dataloader, loss_func, epoch)
        val_end_time = time.time()
        val_duration = (val_end_time - val_start_time) / 60  # 转换为分钟

        # 记录训练历史
        train_losses.append(train_loss)
        val_losses.append(val_loss)
        val_IoUs.append(val_IoU)
        train_durations.append(train_duration)
        val_durations.append(val_duration)

        # 更新学习率（ReduceLROnPlateau 传 val_loss，其余直接 step）
        ModelFactory.scheduler_step(scheduler, config, val_metric=val_loss)
        
        # 记录到TensorBoard（如果可用）
        if has_tensorboard:
            writer.add_scalar('Loss/Train', train_loss, epoch + 1)
            writer.add_scalar('Loss/Validation', val_loss, epoch + 1)
            writer.add_scalar('IoU/Validation', val_IoU, epoch + 1)
            writer.add_scalar('Learning Rate', optimizer.param_groups[0]['lr'], epoch + 1)
    
        # 保存训练日志
        logs = pd.DataFrame({
            'epoch': [i+1 for i in range(epoch+1)],
            'train_losses': train_losses,
            'val_losses': val_losses,
            'val_IoUs': val_IoUs,
            'train_duration':train_durations,
            'val_duration':val_durations,
        })
        logs.to_csv(os.path.join(config.model_save_path, 'train_logs.csv'), sep=',', index=None)
        
        # 保存最佳模型
        if val_IoU > best_IoU:
            best_IoU = val_IoU
            early_stop = config.early_stop
            
            # 保存模型权重
            torch.save(model.state_dict(), config.model_save_path + "/best.pt")
            logging.info("-------- Save Best Model! --------")
            print("-------- Save Best Model! --------")
        else:
            # 早停机制
            early_stop -= 1
            logging.info(f"Early Stop Left: {early_stop}")
            print(f"Early Stop Left: {early_stop}")
        
        print(f"Best IoU {best_IoU:.4f}")
        

        # 检查是否需要早停
        if early_stop == 0:
            logging.info("-------- Early Stop! --------")
            print("-------- Early Stop! --------")
            break
    
    # 关闭TensorBoard SummaryWriter（如果可用）
    if has_tensorboard:
        writer.close()

    #测试最佳模型在train,val,test上的表现
    model = ModelFactory.prepare_model(config.model)
    model.load_state_dict(torch.load(config.model_save_path + "/best.pt"))
    model.to(config.device)
    
    # 测试最佳模型在train集上的表现
    train_loss, train_IoU = test(model, config, train_dataloader, loss_func)
    val_loss, val_IoU = test(model, config, val_dataloader, loss_func)
    test_loss, test_IoU = test(model, config, test_dataloader, loss_func)
    
    # 打印测试结果
    logging.info("-------- Test Results --------")
    print("-------- Test Results --------")
    print(f"Train Loss: {train_loss:.4f}")
    print(f"Train IoU: {train_IoU:.4f}")
    print(f"Val Loss: {val_loss:.4f}")
    print(f"Val IoU: {val_IoU:.4f}")
    print(f"Test Loss: {test_loss:.4f}")
    print(f"Test IoU: {test_IoU:.4f}")

    # 保存测试结果
    with open(os.path.join(config.model_save_path, 'test_config.txt'), 'w') as f:
        for attr_name, value in config:
            f.write(f"{attr_name}: {value} \n")
        f.write(f"Train Loss: {train_loss:.4f}\n")
        f.write(f"Train IoU: {train_IoU:.4f}\n")
        f.write(f"Val Loss: {val_loss:.4f}\n")
        f.write(f"Val IoU: {val_IoU:.4f}\n")
        f.write(f"Test Loss: {test_loss:.4f}\n")
        f.write(f"Test IoU: {test_IoU:.4f}\n\n")
        



def main(config_path):
    """
    启动并执行完整的训练流程。
    
    该函数负责初始化配置、设置随机种子、创建模型保存目录、准备模型和数据、并最终启动训练循环。
    
    参数:
        config_path (str): 训练配置文件的路径（YAML 格式）。
        
    返回:
        None
        
    使用示例:
        main("train_config/BIT.yaml")
    """
    # 初始化配置
    global config
    config = Config(config_path)
    print(f"配置文件: {config_path}")
    print(f"是否可用CUDA: {torch.cuda.is_available()}")
    
    # 设置随机种子
    set_random_seed(config.random_seed)
    
    # 创建模型保存目录
    if not os.path.exists(config.model_save_dir):
        os.makedirs(config.model_save_dir)

    model_folders = [f for f in os.listdir(config.model_save_dir) 
                    if os.path.isdir(os.path.join(config.model_save_dir, f))]
    model_index_list = []
    for f in model_folders:
        try:
            index = int(f.split('_')[-1])
            model_index_list.append(index)
        except (ValueError, IndexError):
            continue
            
    model_index = max(model_index_list) + 1 if model_index_list else 1
    config.model_save_path = os.path.join(config.model_save_dir, f"model_{model_index}")

    os.makedirs(config.model_save_path, exist_ok=True)

    print(f"模型保存路径: {config.model_save_path}")
    
    # 保存配置信息
    shutil.copy(config_path, os.path.join(config.model_save_path, 'config.yaml'))
    
    with open(os.path.join(config.model_save_path, 'train_config.txt'), 'w') as f:
        for attr_name, value in config:
            f.write(f"{attr_name}: {value} \n")
    
    # 准备模型
    model = ModelFactory.prepare_model(config.model)
    
    # 将模型移到指定设备
    model.to(config.device)
    
    # 准备数据加载器
    train_dataloader, val_dataloader,test_dataloader = prepare_dataloader(config,direction="a2b", image_size=(256, 256))
    
    # 定义损失函数
    loss_func = Bce_DiceLoss
    
    # 运行训练
    run_training(model, config, train_dataloader, val_dataloader,test_dataloader, loss_func)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="训练脚本")
    parser.add_argument("--config", type=str, default=r"train_config\BIT.yaml", help="配置文件路径")
    args = parser.parse_args()
    
    main(args.config)
