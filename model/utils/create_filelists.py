import os
from pathlib import Path

def create_filelist(dataset_dir):
    """
    为数据集目录创建train.txt、val.txt、test.txt文件
    """
    dataset_path = Path(dataset_dir)
    
    # 遍历train、val、test目录
    for split in ['train', 'val', 'test']:
        split_path = dataset_path / split
        if not split_path.exists():
            print(f"Warning: {split_path} does not exist")
            continue
        
        # 获取A目录下的所有文件名（假设A、B、label目录下的文件名相同）
        a_dir = split_path / 'A'
        if not a_dir.exists():
            print(f"Warning: {a_dir} does not exist")
            continue
        
        # 获取所有图像文件名
        img_files = [f.name for f in a_dir.glob('*.*') if f.suffix.lower() in ['.png', '.jpg', '.jpeg']]
        
        # 创建.txt文件
        filelist_path = dataset_path / f'{split}.txt'
        with open(filelist_path, 'w') as f:
            for img_file in img_files:
                f.write(f"{img_file}\n")
        
        print(f"Created {filelist_path} with {len(img_files)} files")

if __name__ == "__main__":
    dataset_dir = r'd:\Desktop\drawRoi\model\data'
    create_filelist(dataset_dir)