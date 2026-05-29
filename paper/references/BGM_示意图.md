# BGM 模块架构图

## 上下文位置

```
Backbone(f₁, f₂) → [BGM] → Semantic Tokenizer → Transformer Encoder/Decoder → FDI → 输出
```

## BGM 内部结构

```mermaid
flowchart TB
    %% inputs
    F1_IN["f₁ (B×C×H×W)"]
    F2_IN["f₂ (B×C×H×W)"]

    subgraph CCA["ChannelCrossAttention"]
        %% f2 statistics → modulate f1
        GAP1["GlobalAvgPool<br/>(1×1)"] --> SIG1["σ Sigmoid"] --> G1["门控 G₂"]
        F2_IN --> GAP1
        
        F1_IN --> M1["×"]
        G1 --> M1
        GAMMA["γ (learnable, init=0)"] --> M1
        
        M1 --> A1["+"]
        F1_IN --> A1

        %% f1 statistics → modulate f2
        GAP2["GlobalAvgPool<br/>(1×1)"] --> SIG2["σ Sigmoid"] --> G2["门控 G₁"]
        F1_IN --> GAP2
        
        F2_IN --> M2["×"]
        G2 --> M2
        GAMMA --> M2
        
        M2 --> A2["+"]
        F2_IN --> A2

        %% shared projection
        A1 --> PROJ["共享投影<br/>1×1 Conv + BN"]
        A2 --> PROJ
    end

    %% outputs
    PROJ --> F1_OUT["f₁_enh (B×C×H×W)"]
    PROJ --> F2_OUT["f₂_enh (B×C×H×W)"]
    
    F1_OUT --> TOKEN1["→ Semantic Tokenizer"]
    F2_OUT --> TOKEN2["→ Semantic Tokenizer"]
```

## 核心计算

| 步骤 | 公式 | 说明 |
|------|------|------|
| **① Squeeze** | $g_2 = \frac{1}{HW}\sum_{i,j} f_2[:,:,i,j]$ | 全局平均池化提取通道统计量 |
| **② Gate** | $G_2 = \sigma(g_2)$ | Sigmoid 映射为 [0,1] 门控权重 |
| **③ 残差调制** | $\tilde{f}_1 = f_1 + \gamma \cdot f_1 \odot G_2$ | 门控权重对 f₁ 通道缩放，以残差形式叠加 |
| **④ 投影** | $f_1^{\text{enh}} = \text{BN}(\text{Conv}_{1\times1}(\tilde{f}_1))$ | 共享 1×1 Conv 通道重组 + BN 稳定分布 |

## 关键设计要点

- **交叉调制**：f₂ 的通道统计 → 调制 f₁；f₁ 的通道统计 → 调制 f₂（双向对称）
- **γ = 0 初始化**：训练初期 BGM 输出 ≡ 输入，等价于原始 BIT，保障训练稳定性
- **加法残差**：$f + \gamma \cdot f \odot G$ 而非 $f \odot G$，保留原始特征全部信息
- **共享投影**：两分支共用同一组 1×1 Conv + BN 参数（参数量仅 1,089，+0.0096%）
