# %%
from utils.losses import Bce_DiceLoss
from utils.dataset_BIT import DatasetFromFolder
import torch
import torch.nn as nn
import numpy as np
import random
import os
import logging
from torch.utils.data import DataLoader
import pandas as pd
from utils.metric_tool import ConfuseMatrixMeter
from tqdm import tqdm
from utils.tools import get_gpu_info

# %%
class Config():
    device = 'cuda' # 训练驱动
    model_save_path = 'BASE_Transformerresult/model1' # 保存模型
    early_stop = 10
    random_seed = 42 # 随机种子
    batch_size = 12 # 训练数据批大小
    val_batch_size = 12 # 校验/预测批大小
    epochs = 150 # 训练次数
    learning_rate = 1e-3# 学习率
    l2_weight_decay = 0.05
    def __iter__(self):
        return iter(vars(type(self)).items())
config = Config()
config.device = 'cuda' if torch.cuda.is_available() else 'cpu'

# %%
seed = config.random_seed
random.seed(seed)
os.environ['PYTHONHASHSEED'] = str(seed)
np.random.seed(seed)
torch.manual_seed(seed)
torch.cuda.manual_seed(seed)
torch.backends.cudnn.benchmark = False
torch.backends.cudnn.deterministic = True

# %%
os.makedirs(config.model_save_path, exist_ok=True)
with open(os.path.join(config.model_save_path,'train_config.txt'), 'w') as f:
    for attr_name, value in config:
        f.write(f"{attr_name}: {value} \n")

# %%
direction = "a2b"

# %%
train_set = DatasetFromFolder(r'./data/train', direction,image_size = (256,256))
val_set = DatasetFromFolder(r'./data/val', direction,image_size = (256,256))

# %%
train_dataloader = DataLoader(dataset=train_set, batch_size=config.batch_size, shuffle=True,
                                      drop_last=False)
val_dataloader = DataLoader(dataset=val_set, batch_size=config.val_batch_size, shuffle=False,
                                      drop_last=False)

# %%
# from models.HAFF import ADVNets
# model = ADVNets(input_nbr=3, label_nbr=2)

# %%
#from models.FC_EF import Unet
#model = Unet(in_channels=6, out_channels=2)

# %%
from models.BIT_CD import BASE_Transformer
model = BASE_Transformer(input_nc=3, output_nc=2, token_len=4, resnet_stages_num=5,
                                with_pos='learned')
model.to('cuda')


# %%
loss_func = Bce_DiceLoss

# %%
# 获取BERT模型的所有可训练参数
params = list(model.named_parameters())
# 对除了bias和LayerNorm层的所有参数应用L2正则化
no_decay = ['bias', 'LayerNorm.bias', 'LayerNorm.weight']
# optimizer_grouped_parameters = ([
#             {'params':model.bert.parameters(),'lr':config.learning_rate,'weight_decay': config.l2_weight_decay},
#             {'params':model.pool.parameters(),'lr':1e-3,'weight_decay': config.l2_weight_decay},
#             {'params':model.fc.parameters(),'lr':1e-2,'weight_decay': config.l2_weight_decay},
#     ])
optimizer_grouped_parameters = [
        {'params': [p for n, p in params if not any(nd in n for nd in no_decay)],
         'weight_decay': config.l2_weight_decay},
        {'params': [p for n, p in params if any(nd in n for nd in no_decay)],
         'weight_decay': 0.0}
    ]

# %%
opt = torch.optim.AdamW(optimizer_grouped_parameters, lr=config.learning_rate, betas=(0.9, 0.98), eps=1e-9)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=len(train_dataloader),eta_min = config.learning_rate/5)
# scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt,T_max = 30,eta_min = config.learning_rate/5)
# scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(opt, T_0=3, T_mult=2, eta_min = config.learning_rate/10)

# %%
def train(model, config: Config, train_dataloader: DataLoader,loss_func,epoch):
    logging.info("-------- Training --------")
    print("-------- Training --------")
    pbar = tqdm(total=len(train_dataloader), desc="Training progress")
    train_loss  =  0
    for iter_id, batch in enumerate(train_dataloader):
        a,b,label = batch
        a = a.to(config.device, dtype=torch.float)
        b = b.to(config.device, dtype=torch.float)
        label = label.to(config.device)


        logits = model(a ,b)
        loss = loss_func(logits, label, dice_weight=0.5, bce_weight=0.5)
        train_loss += loss.item()
        opt.zero_grad()
        # scheduler.step()
        loss.backward()
        opt.step()
        allocated_memory,total_memory = get_gpu_info()
        pbar.set_description(f"Epoch {epoch+1}/{config.epochs}  GPU = {allocated_memory:.2f} / {total_memory:.2f}  loss = {train_loss/(iter_id+1):.4f}")
        pbar.update(1)
    scheduler.step()
    pbar.close()
    train_loss/=len(train_dataloader)
    return train_loss

def valid(model, config: Config, val_dataloader: DataLoader,loss_func,epoch):
    logging.info("-------- Valing --------")
    print("-------- Valing --------")
    with torch.no_grad():
        model.eval()
        val_loss = 0
        running_metric = ConfuseMatrixMeter(n_class=2)
        pbar = tqdm(total=len(val_dataloader), desc="Validing progress")
        for iter_id, batch in enumerate(val_dataloader):
            a,b,label = batch
            a = a.to(config.device, dtype=torch.float)
            b = b.to(config.device, dtype=torch.float)
            label = label.to(config.device)

            logits = model(a ,b)
            loss = loss_func(logits, label, dice_weight=0.5, bce_weight=0.5)
            val_loss += loss.item()

            _, logits_cls = torch.max(logits, 1)
            running_metric.update_cm(pr=logits_cls.detach().cpu().numpy(), gt=label.detach().cpu().numpy())

            val_IoU = running_metric.get_scores()['IoU']

            pbar.set_description(f"Epoch {epoch+1}/{config.epochs} loss = {val_loss/(iter_id+1):.4f} Iou = {val_IoU:.4f}")
            pbar.update(1)
        pbar.close()
    val_loss/=len(val_dataloader)
    return val_loss,val_IoU

# %%
def run_epoch(model: nn.Module, config: Config, train_dataloader: DataLoader, val_dataloader: DataLoader,loss_func: nn.Module):
    best_IoU = -1
    best_epoch = -1
    train_losses = []
    val_IoUs = []
    val_losses = []
    early_stop = config.early_stop

    for epoch in range(config.epochs):

        #这是注释
        train_loss = train(model, config, train_dataloader, loss_func, epoch)
        val_loss, val_IoU = valid(model, config, val_dataloader, loss_func, epoch)

        #这是注释
        train_losses.append(train_loss)
        val_losses.append(val_loss)
        val_IoUs.append(val_IoU)
    
        #这是注释
        logs = pd.DataFrame({
            'epoch':[i+1 for i in range(epoch+1)],
            'train_losses':train_losses,
            'val_losses':val_losses,
            'val_IoU':val_IoUs
        })
        logs.to_csv(os.path.join(config.model_save_path, 'train_logs.csv'), sep='\t', index=None)
        
        if val_IoU > best_IoU:
            best_IoU = val_IoU
            best_epoch = epoch + 1
            early_stop = config.early_stop
            torch.save(model.state_dict(), config.model_save_path + "/best.pt")
            logging.info("-------- Save Best Model! --------")
            print("-------- Save Best Model! --------")
        else:
            early_stop -= 1
            logging.info("Early Stop Left: {}".format(early_stop))
            print("Early Stop Left: {}".format(early_stop))
        print(f"Best IoU {best_IoU:.4f}")
        if early_stop == 0:
            logging.info("-------- Early Stop! --------")
            print("-------- Early Stop! --------")
            torch.save(model.state_dict(), config.model_save_path + "/last.pt")
            return
    torch.save(model.state_dict(), config.model_save_path + "/last.pt")

# %%
run_epoch(model, config, train_dataloader, val_dataloader,loss_func)

# %%
asdfsaddas111

# %%
from models.BIT_CD import BASE_Transformer
model = BASE_Transformer(input_nc=3, output_nc=2, token_len=4, resnet_stages_num=5,
                                with_pos='learned')
model.load_state_dict(torch.load(config.model_save_path + "/best.pt"))
model.to(config.device)

# %%
test_set = DatasetFromFolder(r'./data/test', direction,image_size = (256,256),b_dim=3)
test_dataloader = DataLoader(dataset=test_set, batch_size=config.val_batch_size, shuffle=False,
                                      drop_last=False)

# %%
val_loss, val_IoU = valid(model, config, val_dataloader, loss_func, 0)

# %%
val_loss, val_IoU = valid(model, config, test_dataloader, loss_func, 0)

# %%
def valid1(model, config: Config, val_dataloader: DataLoader,loss_func,epoch):
    logging.info("-------- Valing --------")
    print("-------- Valing --------")
    with torch.no_grad():
        model.eval()
        val_loss = 0
        running_metric = ConfuseMatrixMeter(n_class=2)
        pbar = tqdm(total=len(val_dataloader), desc="Validing progress")
        for iter_id, batch in enumerate(val_dataloader):
            a,b,label = batch
            a = a.to(config.device, dtype=torch.float)
            b = b.to(config.device, dtype=torch.float)
            label = label.to(config.device)

            logits = model(a ,b)
            loss = loss_func(logits, label, dice_weight=0.5, bce_weight=0.5)
            val_loss += loss.item()

            _, logits_cls = torch.max(logits, 1)
            running_metric.update_cm(pr=logits_cls.detach().cpu().numpy(), gt=label.detach().cpu().numpy())

            val_IoU = running_metric.get_scores()['IoU']

            pbar.set_description(f"Epoch {epoch+1}/{config.epochs} loss = {val_loss/(iter_id+1):.4f} Iou = {val_IoU:.4f}")
            pbar.update(1)
        pbar.close()
    val_loss/=len(val_dataloader)
    return running_metric

# %%
a = valid1(model, config, test_dataloader, loss_func, 0)

# %%
a.get_scores()

# %%
show_set = DatasetFromFolder(r'show_data', direction,image_size = (256,256),b_dim=3)
show_dataloader = DataLoader(dataset=show_set, batch_size=config.val_batch_size, shuffle=False,
                                      drop_last=False)

# %%
valid(model, config, show_dataloader, loss_func, 0)

# %%
model.eval()

# %%
for iter_id, batch in enumerate(show_dataloader):
    a,b,label = batch
    a = a.to(config.device, dtype=torch.float)
    b = b.to(config.device, dtype=torch.float)
    label = label.to(config.device)
    logits = model(a ,b)
    _, logits_cls = torch.max(logits, 1)

# %%
logits_cls.shape

# %%
logits_cls_ = logits_cls.detach().cpu().numpy()

# %%
show_set.image_filenames

# %%
from PIL import Image

# %%
for iamge_array,file in zip(logits_cls_,show_set.image_filenames):
    image = Image.fromarray(iamge_array.astype('uint8')*255)
    image.save(os.path.join(r'show_data\show_BIT',file))


