import torch
import torch.nn as nn
import torch.nn.functional as F


class SimpleCNN(nn.Module):
    """
    简单的两层CNN模型，用于变化检测测试
    
    模型结构：
    1. 第一层卷积：分别处理两个3通道图像 → 特征提取
    2. 第二层卷积：输出变化掩码
    
    输入：
        x1: 时相1图像，形状为 [B, 3, H, W]
        x2: 时相2图像，形状为 [B, 3, H, W]
    
    输出：
        logits: 变化检测结果，形状为 [B, 2, H, W]
    """
    
    def __init__(self, input_nc=3, output_nc=2, num_filters=16):
        """
        初始化SimpleCNN模型
        
        参数：
            input_nc: 输入图像的通道数，默认3（RGB）
            output_nc: 输出的通道数，默认2（变化和未变化）
            num_filters: 卷积层的滤波器数量，默认16
        """
        super(SimpleCNN, self).__init__()
        
        # 第一层卷积：分别处理每个输入图像
        self.conv1 = nn.Conv2d(input_nc, num_filters, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(num_filters)
        
        # 第二层卷积：输出变化掩码
        self.conv2 = nn.Conv2d(num_filters, output_nc, kernel_size=3, padding=1)
    
    def forward(self, x1, x2):
        """
        前向传播
        
        参数：
            x1: 时相1图像
            x2: 时相2图像
            
        返回：
            logits: 变化检测结果
        """
        # 处理时相1图像
        x1 = F.relu(self.bn1(self.conv1(x1)))  # [B, num_filters, H, W]
        logits1 = self.conv2(x1)  # [B, output_nc, H, W]

        # 处理时相2图像
        x2 = F.relu(self.bn1(self.conv1(x2)))  # [B, num_filters, H, W]
        logits2 = self.conv2(x2)  # [B, output_nc, H, W]

        # 计算两个结果的差异（变化检测）
        logits = torch.abs(logits1 - logits2)  # [B, output_nc, H, W]
        
        return logits


def SimpleCDNet(input_nc=3, output_nc=2, num_filters=16):
    """
    创建SimpleCNN模型的工厂函数
    
    参数：
        input_nc: 输入图像的通道数
        output_nc: 输出的通道数
        num_filters: 卷积层的滤波器数量
        
    返回：
        model: SimpleCNN模型实例
    """
    model = SimpleCNN(input_nc=input_nc, output_nc=output_nc, num_filters=num_filters)
    return model
