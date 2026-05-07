import os
import shutil
from pathlib import Path
import glob
from sklearn.model_selection import train_test_split
from tqdm import tqdm


def find_triplet_files(source_dir):
    """
    查找源目录中所有完整的三元组文件 (flood_vv, opt, vv)
    假设的目录结构: source_dir/{train,val}/{flood_vv,opt,vv}/1.png, 等等
    """
    source_path = Path(source_dir)
    triplets = {}
    
    # 在train和test目录中查找
    for split_dir in ['train', 'test']:
        split_path = source_path / split_dir
        if not split_path.exists():
            continue
        
        # 检查所有三个必需的子目录是否存在
        flood_vv_dir = split_path / 'flood_vv'
        opt_dir = split_path / 'opt'
        vv_dir = split_path / 'vv'
        
        if not all([flood_vv_dir.exists(), opt_dir.exists(), vv_dir.exists()]):
            continue
        
        # 获取每个目录中的所有文件
        flood_vv_files = list(flood_vv_dir.glob('*.*'))
        opt_files = list(opt_dir.glob('*.*'))
        vv_files = list(vv_dir.glob('*.*'))
        
        # 创建字典以便通过文件名快速查找
        flood_vv_dict = {f.stem: f for f in flood_vv_files}
        opt_dict = {f.stem: f for f in opt_files}
        vv_dict = {f.stem: f for f in vv_files}
        
        # 找出所有三个目录中共同存在的文件名
        common_filenames = set(flood_vv_dict.keys()) & set(opt_dict.keys()) & set(vv_dict.keys())
        
        # 添加完整的三元组
        for filename in common_filenames:
            triplet_id = f"{split_dir}_{filename}"
            triplets[triplet_id] = {
                'label': flood_vv_dict[filename],
                'A': opt_dict[filename],
                'B': vv_dict[filename]
            }
    
    return triplets


def copy_files(triplets, split_result, dest_dir):
    """
    将文件复制到目标目录，并保持适当的划分结构，保持原始文件名不变
    新结构: {train,val,test}/{label,A,B}
    """
    dest_path = Path(dest_dir)
    
    # 如果目录不存在，则创建目录
    for split_name in ['train', 'val', 'test']:
        split_dir = dest_path / split_name
        # 创建label、A、B子目录
        (split_dir / 'label').mkdir(parents=True, exist_ok=True)
        (split_dir / 'A').mkdir(parents=True, exist_ok=True)
        (split_dir / 'B').mkdir(parents=True, exist_ok=True)
    
    # 计算总文件数以便显示进度条
    total_files = sum(len(base_names) for base_names in split_result) * 3  # 每个三元组有3个文件
    
    # 创建进度条
    progress_bar = tqdm(total=total_files, desc="复制文件", unit="文件")
    
    # 处理每个划分集合
    for split_name, base_names in zip(['train', 'val', 'test'], split_result):
        split_dir = dest_path / split_name
        
        for base_name in base_names:
            files = triplets[base_name]
            
            # 复制flood_vv文件到label目录，保持原始文件名
            label_src = files['label']
            label_dest = split_dir / 'label' / label_src.name
            shutil.copy2(label_src, label_dest)
            progress_bar.update(1)
            
            # 复制opt文件到A目录，保持原始文件名
            A_src = files['A']
            A_dest = split_dir / 'A' / A_src.name
            shutil.copy2(A_src, A_dest)
            progress_bar.update(1)
            
            # 复制vv文件到B目录，保持原始文件名
            B_src = files['B']
            B_dest = split_dir / 'B' / B_src.name
            shutil.copy2(B_src, B_dest)
            progress_bar.update(1)
    
    # 关闭进度条
    progress_bar.close()


def main():
    # 配置参数
    SOURCE_DIR = r'D:\Desktop\CAU'
    DEST_DIR = r'd:\Desktop\drawRoi\model\data'
    
    # 清理目标目录
    print(f"正在清理目标目录 {DEST_DIR}...")
    if Path(DEST_DIR).exists():
        shutil.rmtree(DEST_DIR)
    
    print(f"正在{SOURCE_DIR}中查找三元组文件...")
    triplets = find_triplet_files(SOURCE_DIR)
    
    if not triplets:
        print("未找到完整的三元组文件！")
        return
    
    print(f"找到{len(triplets)}个完整的三元组。")
    
    # 使用Sklearn的train_test_split进行数据划分
    print("使用Sklearn进行数据划分...")
    base_names = list(triplets.keys())
    
    # 第一次划分：train (80%) 和 temp (20%)
    train, temp = train_test_split(base_names, test_size=0.2, random_state=42, shuffle=True)
    
    # 第二次划分：val (10%) 和 test (10%)，基于temp集合
    val, test = train_test_split(temp, test_size=0.5, random_state=42, shuffle=True)
    
    print(f"划分结果: Train={len(train)}, Val={len(val)}, Test={len(test)}")
    
    print(f"正在将文件复制到{DEST_DIR}...")
    copy_files(triplets, (train, val, test), DEST_DIR)
    
    print("数据划分和复制成功完成！")


if __name__ == "__main__":
    main()