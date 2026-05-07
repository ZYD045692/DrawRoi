from os import listdir
from os.path import join
import random
import numpy as np
from PIL import Image
import torch
import torch.utils.data as data
import torchvision.transforms as transforms
import torchvision.transforms.functional as TF
from utils.tools import is_image_file, load_img


class DatasetFromFolder(data.Dataset):
    def __init__(self, image_dir, direction = "a2b",image_size = (256,256),b_dim = 3,label_use =True):
        super(DatasetFromFolder, self).__init__()
        self.direction = direction
        self.a_path = join(image_dir, "A")
        self.b_path = join(image_dir, "B")
        self.b_dim = b_dim
        self.label_path = join(image_dir, "label")
        self.image_size = image_size
        self.image_filenames = [x for x in listdir(self.a_path) if is_image_file(x)]
        self.label_use  = label_use

        transform_list = [transforms.ToTensor(),
                          transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))]

        self.transform = transforms.Compose(transform_list)

    def __getitem__(self, index):
        a = Image.open(join(self.a_path, self.image_filenames[index])).convert('RGB')
        if self.b_dim ==3:
            b = Image.open(join(self.b_path, self.image_filenames[index])).convert('RGB')
            
        else:
            b = Image.open(join(self.b_path, self.image_filenames[index]))
        
        a = a.resize(self.image_size)
        b = b.resize(self.image_size)
        


        b = np.array(b)  # 转为 NumPy 数组



        if self.b_dim == 1:
            b = torch.tensor(b, dtype=torch.float32)
            b.unsqueeze_(0)
        else:
            # b = np.transpose(b, (2, 0, 1))
            pass



        # a = np.transpose(a, (2, 0, 1))

        

        # a = np.array(a)
        # b = np.array(b)*3
        

        # 将图像转换为 Tensor 格式
        a = TF.to_tensor(a)  # 转换为 Tensor 格式，值在 [0, 1] 范围内
        b = TF.to_tensor(b)  # 同样转换

        # 定义均值和标准差
        mean = torch.tensor([0.5, 0.5, 0.5])  # RGB 图像的均值
        std = torch.tensor([0.5, 0.5, 0.5])   # RGB 图像的标准差

        # 对图像进行标准化
        a = TF.normalize(a, mean, std)  # 对 a 进行标准化处理
        b = TF.normalize(b, mean, std)  # 对 b 进行标准化处理

        

        # a = torch.tensor(a, dtype=torch.float32)
        # b = torch.tensor(b, dtype=torch.float32)
        a = a.to(torch.float32).clone().detach()
        b = b.to(torch.float32).clone().detach()

        if self.label_use:
            label = Image.open(join(self.label_path, self.image_filenames[index])).convert('RGB')
            label = label.resize(self.image_size)
            label = np.transpose(label, (2, 0, 1))
            label = label[0]
            label = np.expand_dims(label, axis=0)  # 在第二个维度上添加新维度
            lbl = np.where(label > 0, 1, label)
            lbl = torch.tensor(lbl)
        else:
            return a,b



        if self.direction == "a2b":#direction 在这里体现区别
            return a, b, lbl
        else:
            return b, a,lbl

    def __len__(self):
        return len(self.image_filenames)
    
