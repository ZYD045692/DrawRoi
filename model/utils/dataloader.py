import os
from PIL import Image
import numpy as np
from torch.utils import data
from utils.transformer import DataAugmentation

class CDDataset(data.Dataset):
    """
    变化检测数据集类，用于加载和处理变化检测任务的数据
    
    数据目录结构要求：
        root_dir/
            train.txt       # 训练集文件名列表
            val.txt         # 验证集文件名列表
            test.txt        # 测试集文件名列表
            train/
                A/          # 时相1图像目录 (RGB格式)
                B/          # 时相2图像目录 (单通道格式)
                label/      # 变化标签目录 (灰度格式)
            val/
                A/          # 时相1图像目录
                B/          # 时相2图像目录
                label/      # 变化标签目录
            test/
                A/          # 时相1图像目录
                B/          # 时相2图像目录
                label/      # 变化标签目录
    
    数据处理流程：
        1. 从指定的txt文件加载图像文件名列表
        2. 根据is_train参数选择数据增强策略
        3. 按索引加载对应的时相1图像、时相2图像和标签
        4. 应用数据增强和转换
        5. 返回处理后的样本字典
    """
    
    def __init__(self, root_dir, split='train', split_='train', img_size=256, is_train=True):
        """
        初始化CDDataset类
        
        参数：
            root_dir (str): 数据集根目录路径
            split (str): 数据集划分类型，可选值为'train', 'val', 'test'
            split_ (str): 备用划分参数（当前未使用）
            img_size (int): 图像大小，默认256x256
            is_train (bool): 是否为训练集，用于选择数据增强策略
        """
        super(CDDataset, self).__init__()
        self.root_dir = root_dir          # 数据集根目录
        self.img_size = img_size          # 图像大小
        self.split = split                # 数据集划分类型
        self.list_path = os.path.join(self.root_dir, self.split + '.txt')  # 文件名列表路径
        self.img_name = np.loadtxt(self.list_path, dtype=np.str_)  # 加载所有图像文件名
        
        # 根据是否为训练集选择数据增强策略
        if is_train:
            # 训练集数据增强配置（与论文3.2.1节表3.2一致）
            self.augm = DataAugmentation(
                img_size=self.img_size,
                with_random_hflip=True,        # 随机水平翻转 p=0.5
                with_random_vflip=True,        # 随机垂直翻转 p=0.5
                with_random_rotate=True,       # 随机旋转 90°/180°/270°
                with_scale_random_crop=True,   # 随机缩放裁剪 [1.0,1.2]
                with_random_blur=True,         # 随机高斯模糊
                random_color_tf=True,          # 色彩抖动 ±0.3
                to_tensor=True                 # 转换为PyTorch张量
            )
        else:
            # 验证/测试集数据增强配置（仅调整大小和转换为张量）
            self.augm = DataAugmentation(
                img_size=self.img_size,
                to_tensor=True
            )


    def __getitem__(self, index):
        """
        根据索引获取单个样本
        
        参数：
            index (int): 样本索引
        
        返回：
            dict: 包含以下键的字典
                - 'name' (str): 图像文件名
                - 'A' (torch.Tensor): 时相1图像 (shape: [3, img_size, img_size])
                - 'B' (torch.Tensor): 时相2图像 (shape: [1, img_size, img_size])
                - 'L' (torch.Tensor): 变化标签 (shape: [1, img_size, img_size])
        """
        name = self.img_name[index]  # 获取当前样本的文件名
        
        # 构建文件路径
        A_path = os.path.join(self.root_dir, self.split, 'A', self.img_name[index])
        B_path = os.path.join(self.root_dir, self.split, 'B', self.img_name[index])
        label_path = os.path.join(self.root_dir, self.split, 'label', self.img_name[index])

        # 加载并处理时相1图像（转换为RGB格式）
        img_A = np.asarray(Image.open(A_path).convert("RGB")).copy()
        
        # 加载并处理时相2图像（转换为RGB格式）
        img_B = np.asarray(Image.open(B_path).convert("RGB")).copy()
        
        # 加载并处理标签（转换为灰度格式）
        label = np.array(Image.open(label_path).convert("L"), dtype=np.uint8).copy()

        # 应用数据增强和转换
        [img_A], [img_B], [label] = self.augm.transform([img_A], [img_B], [label])
        
        # 返回处理后的样本
        return {'name': str(name), 'A': img_A, 'B': img_B, 'L': label}

    def __len__(self):
        """
        获取数据集样本总数
        
        返回：
            int: 数据集样本总数
        """
        return len(self.img_name)

def test_cddataset():
    """
    测试CDDataset
    """
    import torch
    
    # 数据集路径
    dataset_dir = r'd:\Desktop\drawRoi\model\data'
    
    # 测试训练集
    print("Testing train dataset...")
    train_dataset = CDDataset(
        root_dir=dataset_dir,
        split='train',
        img_size=256,
        is_train=True
    )
    
    print(f"Train dataset size: {len(train_dataset)}")
    
    # 测试验证集
    print("\nTesting val dataset...")
    val_dataset = CDDataset(
        root_dir=dataset_dir,
        split='val',
        img_size=256,
        is_train=False
    )
    
    print(f"Val dataset size: {len(val_dataset)}")
    
    # 测试测试集
    print("\nTesting test dataset...")
    test_dataset = CDDataset(
        root_dir=dataset_dir,
        split='test',
        img_size=256,
        is_train=False
    )
    
    print(f"Test dataset size: {len(test_dataset)}")
    
    # 测试__getitem__方法
    print("\nTesting __getitem__...")
    if len(train_dataset) > 0:
        sample = train_dataset[0]
        print(f"Sample keys: {list(sample.keys())}")
        print(f"Sample name: {sample['name']}")
        print(f"Image A shape: {sample['A'].shape}")
        print(f"Image B shape: {sample['B'].shape}")
        print(f"Label shape: {sample['L'].shape}")
        print(f"Image A dtype: {sample['A'].dtype}")
        print(f"Image B dtype: {sample['B'].dtype}")
        print(f"Label dtype: {sample['L'].dtype}")
        print(f"Label min/max: {sample['L'].min()}/{sample['L'].max()}")
        
        # 检查是否为PyTorch张量
        print(f"Image A is tensor: {torch.is_tensor(sample['A'])}")
        print(f"Image B is tensor: {torch.is_tensor(sample['B'])}")
        print(f"Label is tensor: {torch.is_tensor(sample['L'])}")
        
        # 验证张量类型检查
        assert torch.is_tensor(sample['A']), "Image A should be a PyTorch tensor"
        assert torch.is_tensor(sample['B']), "Image B should be a PyTorch tensor"
        assert torch.is_tensor(sample['L']), "Label should be a PyTorch tensor"
    
    # 测试数据加载器
    print("\nTesting DataLoader...")
    from torch.utils.data import DataLoader
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=4,
        shuffle=True,
        num_workers=0
    )
    
    # 迭代一个批次
    for batch in train_loader:
        print(f"Batch keys: {list(batch.keys())}")
        print(f"Batch A shape: {batch['A'].shape}")
        print(f"Batch B shape: {batch['B'].shape}")
        print(f"Batch L shape: {batch['L'].shape}")
        
        # 检查批次数据是否为PyTorch张量
        print(f"Batch A is tensor: {torch.is_tensor(batch['A'])}")
        print(f"Batch B is tensor: {torch.is_tensor(batch['B'])}")
        print(f"Batch L is tensor: {torch.is_tensor(batch['L'])}")
        
        # 验证批次张量类型检查
        assert torch.is_tensor(batch['A']), "Batch A should be a PyTorch tensor"
        assert torch.is_tensor(batch['B']), "Batch B should be a PyTorch tensor"
        assert torch.is_tensor(batch['L']), "Batch L should be a PyTorch tensor"
        break
    
    print("\nAll tests passed!")

if __name__ == "__main__":
    test_cddataset()