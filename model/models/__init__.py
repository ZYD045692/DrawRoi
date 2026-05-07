"""
模型模块初始化文件

导入每个模型文件中的主要类，便于统一访问
"""

# 从BIT_CD.py导入主要类
from .BIT_CD import BIT

# 从DSIFN.py导入主要类
from .DSIFN import DSIFN

# 从DTCDSCN.py导入主要类和函数
from .DTCDSCN import DTCDSCN

# 从FC_EF.py导入主要类
from .FC_EF import FC_EF

# 从HAFF.py导入主要类
from .HAFF import HAFF

# 从resnet.py导入主要类
from .resnet import ResNet

# 从simple_cnn.py导入简单CNN模型
from .simple_cnn import SimpleCNN, SimpleCDNet

__all__ = [
    'BIT',  # BIT_CD模型的主要类
    'DSIFN',             # DSIFN模型的主要类
    'DTCDSCN',       # DTCDSCN模型的主要类
    'FC_EF',              # FC_EF模型的主要类
    'HAFF',           # HAFF模型的主要类        
    'SimpleCNN',         # 简单CNN模型
    'SimpleCDNet'        # 简单CNN模型工厂函数
]