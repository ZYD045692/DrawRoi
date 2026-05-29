import torch
import torch.optim as optim
import torch.optim.lr_scheduler as lr_scheduler
from .BIT_CD import BIT
from .DSIFN import DSIFN
from .DTCDSCN import DTCDSCN
from .FC_EF import FC_EF
from .HAFF import HAFF
from .simple_cnn import SimpleCNN, SimpleCDNet
from .BGM_BIT import BGM_BIT
from .BGM_BIT_gamma2 import BGM_BIT_gamma2


# ──────────────────────────────────────────────
# 模型字典
# ──────────────────────────────────────────────
model_dict = {
    "BIT":         BIT,
    "DSIFN":       DSIFN,
    "DTCDSCN":     DTCDSCN,
    "FC_EF":       FC_EF,
    "HAFF":        HAFF,
    "SimpleCNN":   SimpleCNN,
    "SimpleCDNet": SimpleCDNet,
    "BIT-BGM":    BGM_BIT,
    "BGM_BIT_gamma2": BGM_BIT_gamma2,
}

# ──────────────────────────────────────────────
# 优化器字典
# key  : config.optimizer 的值
# value: (优化器类, 额外默认参数字典)
#
#   AdamW  —— 变化检测/分割最常用，收敛快且泛化好
#   Adam   —— 无 decoupled weight decay 的经典版本
#   SGD    —— 配合 momentum + Cosine 可达极佳效果
#   RAdam  —— Adam 修正版，训练初期更稳定
# ──────────────────────────────────────────────
optimizer_dict = {
    "AdamW": (optim.AdamW, {"betas": (0.9, 0.999), "eps": 1e-8}),
    "Adam":  (optim.Adam,  {"betas": (0.9, 0.999), "eps": 1e-8}),
    "SGD":   (optim.SGD,   {"momentum": 0.9, "nesterov": True}),
    "RAdam": (optim.RAdam, {"betas": (0.9, 0.999), "eps": 1e-8}),
}


# ──────────────────────────────────────────────
# 调度器工厂函数
# 统一签名: (optimizer, config, train_dataloader) -> scheduler
#
#   CosineAnnealing    —— 余弦退火，T_max = 每 epoch 的 batch 数
#   CosineWarmRestarts —— 周期性重启余弦退火，T_0 = 1 epoch 步数，T_mult=2
#   StepLR             —— 每 scheduler_step_size epoch 衰减一次
#   ReduceLROnPlateau  —— 监控 val 指标平台期自动衰减
#   Poly               —— 多项式衰减，语义分割经典选择
# ──────────────────────────────────────────────
def _cosine_annealing(opt, config, dl):
    # scheduler_T_max  : 余弦半周期步数，默认 = 每 epoch 的 batch 数
    # scheduler_eta_min: 最低学习率，默认 = lr / 10
    T_max   = getattr(config, 'scheduler_T_max',   None) or len(dl)
    eta_min = getattr(config, 'scheduler_eta_min', None) or config.learning_rate / 10
    return lr_scheduler.CosineAnnealingLR(opt, T_max=T_max, eta_min=eta_min)


def _cosine_warm_restarts(opt, config, dl):
    # scheduler_T_0    : 第一个重启周期步数，默认 = 每 epoch 的 batch 数
    # scheduler_T_mult : 每次重启后周期倍数，默认 2
    # scheduler_eta_min: 最低学习率，默认 = lr / 10
    T_0     = getattr(config, 'scheduler_T_0',     None) or len(dl)
    T_mult  = getattr(config, 'scheduler_T_mult',  2)
    eta_min = getattr(config, 'scheduler_eta_min', None) or config.learning_rate / 10
    return lr_scheduler.CosineAnnealingWarmRestarts(
        opt, T_0=T_0, T_mult=T_mult, eta_min=eta_min
    )


def _step_lr(opt, config, dl):
    # scheduler_step_size: 每 N epoch 衰减一次，默认 10
    # scheduler_gamma    : 衰减系数，默认 0.5
    step_size = getattr(config, 'scheduler_step_size', 10)
    gamma     = getattr(config, 'scheduler_gamma',     0.5)
    return lr_scheduler.StepLR(opt, step_size=step_size, gamma=gamma)


def _reduce_on_plateau(opt, config, dl):
    # scheduler_patience: 容忍不改善的 epoch 数，默认 3
    # scheduler_gamma   : 衰减系数，默认 0.5
    # scheduler_min_lr  : 最低学习率，默认 = lr / 100
    patience = getattr(config, 'scheduler_patience', 3)
    factor   = getattr(config, 'scheduler_gamma',   0.5)
    min_lr   = getattr(config, 'scheduler_min_lr',  None) or config.learning_rate / 100
    return lr_scheduler.ReduceLROnPlateau(
        opt, mode='min', factor=factor, patience=patience, min_lr=min_lr
    )


def _poly_lr(opt, config, dl):
    # scheduler_power      : 多项式幂次，默认 0.9
    # scheduler_total_steps: 总步数，默认 = epoch 数 × 每 epoch batch 数
    power       = getattr(config, 'scheduler_power',       0.9)
    total_steps = getattr(config, 'scheduler_total_steps', None) or len(dl) * config.epochs

    def poly_lambda(step):
        return max((1 - step / total_steps) ** power, 1e-6)

    return lr_scheduler.LambdaLR(opt, lr_lambda=poly_lambda)


scheduler_dict = {
    "CosineAnnealing":    _cosine_annealing,
    "CosineWarmRestarts": _cosine_warm_restarts,
    "StepLR":             _step_lr,
    "ReduceLROnPlateau":  _reduce_on_plateau,
    "Poly":               _poly_lr,
}


class ModelFactory:
    def prepare_model(model_name):
        """
        根据名称创建并返回模型实例。

        参数:
            model_name: 模型名称，对应 model_dict 的 key
                        可选: BIT / DSIFN / DTCDSCN / FC_EF / HAFF
                              / SimpleCNN / SimpleCDNet

        YAML 示例:
            model: BIT
        """
        if model_name not in model_dict:
            raise ValueError(
                f"未知模型: '{model_name}'，可选: {list(model_dict.keys())}"
            )
        return model_dict[model_name]()

    def prepare_optimizer(model, config):
        """
        根据 config.optimizer 名称创建优化器。
        bias / LayerNorm 参数统一不施加 weight_decay。

        config 字段:
            optimizer       : 优化器名称（默认 AdamW）
                              可选: AdamW / Adam / SGD / RAdam
            learning_rate   : 基础学习率
            l2_weight_decay : weight decay 系数

        YAML 示例:
            optimizer: AdamW
            learning_rate: 1e-3
            l2_weight_decay: 0.05
        """
        name = getattr(config, 'optimizer', 'AdamW')
        if name not in optimizer_dict:
            raise ValueError(
                f"未知优化器: '{name}'，可选: {list(optimizer_dict.keys())}"
            )

        opt_cls, extra_kwargs = optimizer_dict[name]

        # bias / LayerNorm 不施加 weight_decay
        no_decay = ['bias', 'LayerNorm.bias', 'LayerNorm.weight']
        params = list(model.named_parameters())
        grouped = [
            {
                'params': [p for n, p in params
                           if not any(nd in n for nd in no_decay)],
                'weight_decay': config.l2_weight_decay,
            },
            {
                'params': [p for n, p in params
                           if any(nd in n for nd in no_decay)],
                'weight_decay': 0.0,
            },
        ]
        return opt_cls(grouped, lr=config.learning_rate, **extra_kwargs)

    def prepare_scheduler(optimizer, config, train_dataloader):
        """
        根据 config.scheduler 名称创建学习率调度器。

        config 字段:
            scheduler              : 调度器名称（默认 CosineAnnealing）
                                     可选: CosineAnnealing / CosineWarmRestarts
                                           / StepLR / ReduceLROnPlateau / Poly
            learning_rate          : 基础学习率（用于计算 eta_min）
            scheduler_step_size    : [StepLR] 衰减间隔 epoch 数，默认 10
            scheduler_gamma        : [StepLR / ReduceLROnPlateau] 衰减系数，默认 0.5
            scheduler_patience     : [ReduceLROnPlateau] 容忍 epoch 数，默认 3
            scheduler_power        : [Poly] 多项式幂次，默认 0.9

        YAML 示例:
            scheduler: CosineAnnealing

            # 使用 StepLR:
            # scheduler: StepLR
            # scheduler_step_size: 10
            # scheduler_gamma: 0.5

        注意:
            ReduceLROnPlateau 返回的调度器需在训练循环中手动传入监控指标:
                scheduler.step(val_loss)
            其余调度器直接调用 scheduler.step() 即可。
        """
        name = getattr(config, 'scheduler', 'CosineAnnealing')
        # scheduler: null 或不填时不使用调度器
        if not name or str(name).lower() in ('none', 'null', 'false', 'no'):
            return None
        if name not in scheduler_dict:
            raise ValueError(
                f"未知调度器: '{name}'，可选: {list(scheduler_dict.keys())}"
            )
        return scheduler_dict[name](optimizer, config, train_dataloader)

    def scheduler_step(scheduler, config, val_metric=None):
        """
        根据调度器类型以正确的方式调用 scheduler.step()。
        应在每个 epoch 结束（验证之后）调用。

        调用规则:
            ReduceLROnPlateau —— 需传入监控指标（如 val_loss），
                                  内部调用 scheduler.step(val_metric)
            其他所有调度器    —— 直接调用 scheduler.step()

        参数:
            scheduler  : 学习率调度器实例
            config     : 训练配置（用于读取 scheduler 名称）
            val_metric : 验证指标（仅 ReduceLROnPlateau 使用，默认 None）

        YAML 对应:
            scheduler: ReduceLROnPlateau   # 此时必须保证 val_metric 有值
        """
        name = getattr(config, 'scheduler', 'CosineAnnealing')
        # scheduler 为 None 时跳过（config.scheduler: null）
        if scheduler is None:
            return
        if name == 'ReduceLROnPlateau':
            if val_metric is None:
                raise ValueError(
                    "ReduceLROnPlateau 需要传入 val_metric（如 val_loss）"
                )
            scheduler.step(val_metric)
        else:
            scheduler.step()