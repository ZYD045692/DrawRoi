import torch
import shutil

weight_path = 'D:/Desktop/drawRoi/weights/model_13/best.pt'

# 备份原文件
backup_path = weight_path + '.backup'
shutil.copy(weight_path, backup_path)
print(f"已备份到: {backup_path}")

# 加载并修改
state_dict = torch.load(weight_path, map_location='cpu')
new_state_dict = {}
for key, value in state_dict.items():
    if key.startswith('bia.'):
        new_key = key.replace('bia.', 'bgm.', 1)
        new_state_dict[new_key] = value
    else:
        new_state_dict[key] = value

# 覆盖保存
torch.save(new_state_dict, weight_path)
print(f"已更新原文件: {weight_path}")