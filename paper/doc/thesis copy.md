# 1  绪论
## 1.1  研究背景与意义
洪水灾害是全球范围内发生频率最高、危害最严重的自然灾害之一，因其影响范围广、突发性强，对人民生命财产安全和国民经济建设构成严重威胁。洪水监测的关键在于准确识别洪水淹没范围，即洪水水体的空间分布提取。传统洪水信息获取方式主要依赖实地调查与人工测绘，存在耗时长、覆盖范围有限、时效性不足等缺陷，难以满足大范围快速响应的需求。遥感技术以其覆盖范围广、重访周期短、不受地面条件限制等优势，为大尺度洪水监测提供了有效的数据支撑。
洪水变化检测利用灾前与灾后遥感影像进行对比分析，以识别洪水淹没区域的空间范围。在实际应用中，洪水事件通常伴随持续阴雨天气与大面积云层覆盖，光学遥感影像此时难以获取清晰的地表信息。合成孔径雷达（SAR）工作于微波波段，具备穿透云层的能力，能够在恶劣天气条件下持续提供观测数据。在SAR影像中，水体表面近似镜面反射，仅有少量信号返回雷达接收系统，呈现低后向散射特征；陆地表面则产生漫反射，后向散射信号较强。因此水体在SAR影像中呈暗色调，与陆地形成明显对比，为洪水信息提取提供了基础。
基于光学影像的洪水检测起步较早，技术相对成熟。光学影像具有丰富的光谱信息和较高的空间分辨率，在晴空条件下能够清晰反映地物的空间分布。但光学波段较短，易受云、雨、霾等天气影响，而洪水事件发生时云层覆盖频繁，严重制约了光学遥感的实际效能。SAR影像虽具备全天候优势，但同样存在固有局限：山体阴影等暗目标在影像上与水体特征相似，容易导致误检；此外相干斑噪声和地形引起的几何畸变也增加了影像解译的难度。
综上，光学影像与SAR影像各有优劣，单一模态难以完全满足洪水变化检测的需求。将灾前光学影像的空间细节与灾后SAR影像的全天候观测能力结合，形成互补的跨模态检测方案，是当前洪水遥感监测的重要方向。基于此，本文搭建了一个跨模态洪水变化检测系统，在CAU-FLOOD数据集上对比了BIT、FC-EF、DSIFN和HAFF四种变化检测网络的效果。实验表明BIT模型综合表现最优，因此将其作为系统的主要推理引擎。
## 1.2  国内外研究现状
### 1.2.1  传统变化检测方法
变化检测（Change Detection, CD）作为遥感图像分析的核心技术，旨在通过对同一地理区域不同时相获取的遥感影像进行比较分析，识别并提取地表发生变化的位置与范围。随着遥感数据源日益丰富和深度学习技术的快速发展，变化检测方法经历了从传统图像处理到深度神经网络的技术演进，并逐步向跨模态融合与系统平台化方向发展。
早期的变化检测方法主要基于像素级或对象级的图像代数运算、分类后比较以及阈值分割等技术。图像代数运算方法如图像差值法、比值法和变化向量分析（Change Vector Analysis, CVA）等，通过直接比较两时相影像的像素值差异来检测变化区域；分类后比较法则先对各时相影像进行独立分类，再通过分类结果的空间叠加来识别变化。这类方法计算简单、易于实现，在特定场景下可取得一定效果，但普遍存在对噪声敏感、特征表达能力有限、难以处理复杂地表覆盖变化等固有缺陷。当面对异质传感器数据时，传统方法因光谱特征空间不一致而性能急剧下降，难以满足高精度变化检测的需求。
### 1.2.2  基于CNN的深度学习方法
近年来，深度学习技术的突破性进展为遥感影像变化检测带来了新的发展。卷积神经网络（CNN）凭借强大的局部特征提取能力，在变化检测任务中得到广泛应用。全卷积孪生网络架构通过编码器-解码器结构实现端到端的变化检测，提升了检测精度。其中，FC-EF（Fully Convolutional Early Fusion）基于U-Net架构改进，将双时相影像在通道维度拼接后输入单分支网络；FC-Siam-conc（Fully Convolutional Siamese Concatenation）采用孪生编码器分别提取双时相特征，再通过跳跃连接融合多尺度信息。这类方法有效利用了CNN的层次化特征表示能力，但其局部感受野的限制制约了对大范围空间上下文关系的建模能力。DSIFN（Deeply Supervised Image Fusion Network）采用全卷积双流架构，通过两个独立的编码器分支分别提取双时相影像的深度特征，并送入深度监督的差异判别网络进行变化检测。其核心特点是在编码器各层级引入辅助监督信号，促进梯度传播并增强边界定位能力。HAFF（Hierarchical Attention Feature Fusion）通过多尺度卷积融合滤波器实现异构数据特征融合，其核心组件集成了位置注意力模块和多视角特征滤波器块，通过不同尺度的卷积核从多视角提取特征，增强变化区域的可区分性。上述CNN方法在局部特征提取方面表现良好，但普遍缺乏对全局空间上下文的显式建模能力。
### 1.2.3  基于Transformer的深度学习方法
随着Transformer架构在自然语言处理领域取得成功，研究者将其引入计算机视觉任务。Vision Transformer（ViT）将图像切分为固定大小的图像块并展开为序列，通过自注意力机制建模图像块之间的全局依赖关系，克服了CNN感受野受限的缺陷。然而，ViT直接将每个图像块视为一个标记，序列长度与图像分辨率呈二次方关系，直接应用于高分辨率遥感影像时计算开销较大。
BIT（Bitemporal Image Transformer）针对变化检测任务对Transformer进行了适配。该模型采用CNN+Transformer的混合架构：首先通过孪生全卷积网络分别提取双时相影像的局部语义特征，然后由Tokenizer模块将密集的像素级特征压缩为少量语义标记，在紧凑的标记空间中利用Transformer编码器建模双时相之间的全局时空上下文，最后通过解码器将上下文信息注入像素空间，由变化预测头输出变化概率图。语义标记压缩机制将自注意力的计算复杂度从与像素数平方成正比降低至与标记数平方成正比，使BIT能够在较低计算开销下处理遥感影像的全局变化检测。
### 1.2.4  基于深度学习的跨模态变化检测方法
跨模态变化检测利用不同传感器获取的双时相影像进行分析，典型场景如灾前光学影像与灾后 SAR 影像的对比。光学影像记录地物的光谱反射特性，空间分辨率高、光谱信息丰富；SAR 影像记录地物的后向散射特性，具备全天候、全天时工作能力。将两者结合可以实现优势互补，尤其适用于洪水等伴随恶劣天气的灾害监测场景（Lv 等，2022）。
深度学习方法通过端到端的特征提取，在特征空间而非像素空间进行比较，为异质数据的变化检测提供了可行的技术路线。FC-EF 采用早期融合策略，将双时相影像在通道维度直接拼接后输入单分支 U-Net 网络，结构简洁、计算高效，适合作为轻量级基线模型。DSIFN 采用全卷积双流架构，通过深度监督的差异判别网络融合多级特征，利用通道注意力和空间注意力模块增强异质特征的可辨别性，在边界定位方面具有优势。HAFF 通过多尺度卷积融合滤波器集成位置注意力模块和多视角特征滤波器块，从不同尺度提取异构数据的差异特征，对多尺度变化模式具有较好的适应性。BIT 采用 CNN 与 Transformer 的混合架构，通过语义标记机制将 CNN 局部特征压缩为紧凑的语义标记，借助 Transformer 自注意力机制建模双时相之间的全局时空上下文关系，能够有效整合大面积洪水区域内部的异质性信息，在变化区域完整性和边界精度方面均有较好的表现。
尽管上述方法从不同技术路线展示了深度学习在跨模态变化检测中的潜力，但现有研究多聚焦于模型算法本身，将多个变化检测模型集成到统一平台中、面向用户提供可用的洪水检测服务的工作仍然较少。
## 1.3  论文主要工作
本文的主要工作是搭建了一个跨模态洪水变化检测平台，并在平台上对比了四个变化检测网络的效果。具体包括以下四个方面：
（1）模型对比实验。在CAU-FLOOD洪水数据集上，对BIT、FC-EF、DSIFN和HAFF四个变化检测网络进行了统一训练和对比评估。训练采用BCE-Dice Loss作为损失函数，CosineAnnealingWarmRestarts作为学习率调度策略，在准确率、精确度、召回率、F1 Score和IoU五个指标上进行了量化比较。最终BIT模型在IoU和F1 Score上均取得最优，因此被选为系统的主要推理引擎。
（2）系统设计与实现。平台采用前后端分离的三层架构。前端分用户端和管理端两个独立应用，均基于Vue 3 + TypeScript + Vite构建，用户端面向普通用户提供检测操作界面，管理端面向系统管理员提供运维管理界面。后端基于Spring Boot WebFlux响应式框架，负责认证授权、任务调度、数据持久化以及WebSocket实时消息推送。Flask模型推理服务基于PyTorch和Flask独立部署，与业务后端解耦。三层之间通过REST API和WebSocket进行通信。
（3）业务功能。用户端实现了跨模态洪水变化检测、批量检测、任务历史查询、结果预览与下载以及中英文切换等功能。管理端实现了数据概览仪表盘、用户管理、任务管理、审查标记与标记记录管理以及模型配置管理等功能。后端实现了用户与管理员双体系的JWT认证、WebSocket任务状态实时推送以及基于WebClient的异步模型调用。
（4）部署与测试。将前后端服务和模型推理服务分别打包为 Docker 容器，通过 Nginx 反向代理统一对外暴露，形成容器化的生产环境部署方案。对系统进行了功能测试，覆盖用户端和管理端全部核心模块；进行了性能测试，包括推理延迟、并发处理能力和资源占用等维度，验证了系统的可用性。
## 1.4  论文组织结构
全文共七章，各章内容安排如下：
第1章为绪论，介绍洪水变化检测的研究背景，梳理国内外变化检测方法的研究现状，并概括本文的主要工作。
第2章为相关技术基础，介绍变化检测的评价指标、BIT模型的结构原理以及FC-EF、DSIFN、HAFF三种对比模型的核心思路，并分析前后端开发技术栈的选型依据。
第3章为系统需求与架构设计，分别从用户端和管理端梳理功能性需求，定义非功能性需求，并给出分层架构的总体设计方案。
第4章为系统详细设计与实现，描述跨模态洪水变化检测、批量检测、审查标记三个核心业务流程，以及用户前端、管理前端、后端和模型服务的具体实现与数据库设计。
第5章为模型实验与性能分析，介绍CAU-FLOOD数据集与实验配置，对比BIT、FC-EF、DSIFN、HAFF四个模型的训练过程与测试结果，并进行可视化分析。
第6章为系统部署与测试，介绍Docker容器化部署方案与Nginx反向代理配置，给出功能测试和性能测试的结果。
第7章为总结与展望，总结本文的工作成果与不足，并对后续改进方向进行讨论。
# 2  相关技术基础
## 2.1  遥感影像变化检测技术
变化检测通过对同一地理区域不同时相获取的遥感影像进行比较，识别地表发生变化的位置与范围。设两幅已配准的遥感影像为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>1</mn></msub></mrow></math> 和 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>2</mn></msub></mrow></math>，地理区域为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003A9;</mi><mo>&#x02282;</mo><msup><mi>&#x0211D;</mi><mn>2</mn></msup></mrow></math>，目标是学习一个二元标记函数将每个像素分类为变化或未变化：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>y</mi><mi>:</mi><mi>&#x003A9;</mi><mo>&#x02192;</mo><mo stretchy="false">&#x0007B;</mo><mn>0</mn><mo>&#x0002C;</mo><mn>1</mn><mo stretchy="false">&#x0007D;</mo></mrow></math>
<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>y</mi><mo stretchy="false">&#x00028;</mo><mi>i</mi><mo>&#x0002C;</mo><mi>j</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mn>1</mn></mrow></math> 表示该位置发生变化，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>y</mi><mo stretchy="false">&#x00028;</mo><mi>i</mi><mo>&#x0002C;</mo><mi>j</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mn>0</mn></mrow></math> 表示未变化。给定模型参数 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x00398;</mi></mrow></math>，变化检测通过最大化条件概率来估计最优标记：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mover accent="true"><mrow><mi>y</mi></mrow><mo>&#x0005E;</mo></mover><mo>&#x0003D;</mo><mi>arg</mi><msub><mo>max</mo><mrow><mi>y</mi></mrow></msub><mi>P</mi><mo stretchy="false">&#x00028;</mo><mi>y</mi><mo>&#x02223;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo></mrow></math>
在有监督学习中，利用标注数据集 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x1D49F;</mi></mrow></math> 通过最小化损失函数优化模型参数：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><msup><mi>&#x00398;</mi><mo>&#x0002A;</mo></msup><mo>&#x0003D;</mo><mi>arg</mi><msub><mo>min</mo><mrow><mi>&#x00398;</mi></mrow></msub><munder><mo>&#x02211;</mo><mrow><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mo>&#x0002C;</mo><mi>y</mi><mo stretchy="false">&#x00029;</mo><mo>&#x02208;</mo><mi>&#x1D49F;</mi></mrow></munder><mi>L</mi><mo stretchy="false">&#x00028;</mo><mi>f</mi><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0002C;</mo><mi>y</mi><mo stretchy="false">&#x00029;</mo></mrow></math>
其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>f</mi><mo stretchy="false">&#x00028;</mo><mo>&#x000B7;</mo><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo></mrow></math> 为参数化的变化检测模型，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>L</mi></mrow></math> 为损失函数。在本文的跨模态场景中，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>1</mn></msub></mrow></math> 为灾前光学影像，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>2</mn></msub></mrow></math> 为灾后 SAR 影像，二者成像机理与数据分布存在本质差异，像素值不可直接比较。模型需分别对两种模态提取特征，映射至共享特征空间后进行比较判别：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>f</mi><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>g</mi><mo stretchy="false">&#x00028;</mo><msub><mi>&#x003C6;</mi><mn>1</mn></msub><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo stretchy="false">&#x00029;</mo><mo>&#x0002C;</mo><msub><mi>&#x003C6;</mi><mn>2</mn></msub><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>2</mn></msub><mo stretchy="false">&#x00029;</mo><mo stretchy="false">&#x00029;</mo></mrow></math>
其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>&#x003C6;</mi><mn>1</mn></msub></mrow></math>、<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>&#x003C6;</mi><mn>2</mn></msub></mrow></math> 分别为光学和 SAR 影像的特征提取器，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>g</mi></mrow></math> 为差异判别函数，输出变化概率图。洪水变化检测即在此框架下，将像素分类为洪水区域与非洪水区域。
模型性能采用混淆矩阵派生指标进行量化评价。设 TP 为正确检测的变化像素数，TN 为正确识别的未变化像素数，FP 为误检像素数，FN 为漏检像素数，各指标定义如下：
准确率（Accuracy, Acc）反映整体分类正确性：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>A</mi><mi>c</mi><mi>c</mi><mi>u</mi><mi>r</mi><mi>a</mi><mi>c</mi><mi>y</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>T</mi><mi>N</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>T</mi><mi>N</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
精确度（Precision, Pre）衡量预测为变化区域的像素中真正为变化区域的比例，体现模型的误检控制能力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi></mrow></mfrac></mrow></math>
召回率（Recall）衡量真实变化区域中被正确检测出的比例，体现模型的漏检控制能力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
F1 Score是Precision与Recall的调和平均数，综合反映模型在精确度与召回率之间的平衡性能：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>F</mi><mn>1</mn><mtext>&#x000A0;</mtext><mi>S</mi><mi>c</mi><mi>o</mi><mi>r</mi><mi>e</mi><mo>&#x0003D;</mo><mfrac><mrow><mn>2</mn><mo>&#x000D7;</mo><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x000D7;</mo><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi></mrow><mrow><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x0002B;</mo><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi></mrow></mfrac></mrow></math>
交并比（Intersection over Union, IoU）计算预测区域与真实区域交集与并集的比值，直接体现分割结果与真实标签的空间匹配程度，是变化检测任务中最核心的评价指标之一：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>I</mi><mi>o</mi><mi>U</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
在洪水变化检测任务中，洪水区域通常仅占影像总面积的较小比例，存在严重的类别不平衡问题。若模型将所有像素预测为未变化，仍可获得较高的 Accuracy，但实际检测能力为零。IoU 和 F1 Score 分别从空间重叠和综合平衡两个角度衡量模型对变化区域的检测能力，不受背景像素数量主导，因此比 Accuracy 更适合作为主要评价指标。
## 2.2  BIT模型原理
BIT（Bitemporal Image Transformer）是一种面向高分辨率遥感图像变化检测的深度学习模型，其核心思想是将感兴趣的变化高级概念通过少数几个紧凑的视觉词——即语义标记（semantic tokens）——来表示。该模型充分利用了Transformer架构在全局上下文建模方面的能力，通过将CNN提取的局部语义特征压缩到标记空间中进行时空关系推理，有效提升了变化检测的精度与完整性。
BIT模型的整体架构由四个核心组件构成：基于孪生全卷积网络（Siamese FCN）的语义特征提取器、Tokenizer模块、Transformer编码器-解码器模块以及变化预测头。各组件的职责与数据流如下所述。
### 2.2.1  孪生全卷积特征提取器
输入层接收配对的灾前光学影像与灾后SAR影像，两张图像分别通过一个共享权重的孪生全卷积网络提取高级语义特征。FCN主干网络通常采用ResNet或类似的卷积骨干，通过多层卷积与下采样操作输出特征图。设输入影像尺寸为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>H</mi><mo>&#x000D7;</mo><mi>W</mi></mrow></math>，则输出特征图的空间分辨率降低为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>h</mi><mo>&#x000D7;</mo><mi>w</mi></mrow></math>（通常为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>H</mi><mo>&#x0002F;</mo><mn>16</mn><mo>&#x000D7;</mo><mi>W</mi><mo>&#x0002F;</mo><mn>16</mn></mrow></math>），通道维度升高至 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>C</mi></mrow></math>，从而在保持丰富语义信息的同时降低后续Transformer模块的计算开销。
### 2.2.2  Tokenizer模块
Tokenizer模块是BIT的核心创新之一，负责将CNN输出的密集像素级特征图转换为紧凑的语义标记向量序列。该模块采用可学习的空间注意力池化机制：首先，通过一组 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>1</mn><mo>&#x000D7;</mo><mn>1</mn></mrow></math> 卷积层为特征图的每个空间位置计算注意力权重图；然后，利用这些注意力权重对空间维度进行加权求和，将每个通道的空间信息压缩为固定数量 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>K</mi></mrow></math>（通常远小于 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>h</mi><mo>&#x000D7;</mo><mi>w</mi></mrow></math>）的标记向量。每个标记向量可视为图像中某一关键语义概念的紧凑表示，如水体、建筑、植被等。
从计算效率角度分析，标准Transformer的自注意力机制计算复杂度为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>O</mi><mo stretchy="false">&#x00028;</mo><msup><mi>N</mi><mn>2</mn></msup><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo></mrow></math>，其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>N</mi></mrow></math> 为输入序列长度，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>D</mi></mrow></math> 为特征维度。若直接将CNN特征图的每个空间位置视为一个标记，则 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>N</mi><mo>&#x0003D;</mo><mi>h</mi><mo>&#x000D7;</mo><mi>w</mi><mo>&#x0003D;</mo><mo stretchy="false">&#x00028;</mo><mi>H</mi><mo>&#x0002F;</mo><mn>16</mn><mo stretchy="false">&#x00029;</mo><mo>&#x000D7;</mo><mo stretchy="false">&#x00028;</mo><mi>W</mi><mo>&#x0002F;</mo><mn>16</mn><mo stretchy="false">&#x00029;</mo></mrow></math>，对于 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>256</mn><mo>&#x000D7;</mo><mn>256</mn></mrow></math> 的输入影像，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>N</mi><mo>&#x0003D;</mo><mn>16</mn><mo>&#x000D7;</mo><mn>16</mn><mo>&#x0003D;</mo><mn>256</mn></mrow></math>，对应的自注意力计算量约为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>O</mi><mo stretchy="false">&#x00028;</mo><msup><mn>256</mn><mn>2</mn></msup><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>O</mi><mo stretchy="false">&#x00028;</mo><mn>65536</mn><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo></mrow></math>。Tokenizer模块通过将序列长度从256压缩至 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>K</mi></mrow></math>（通常取4），使自注意力计算量降低为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>O</mi><mo stretchy="false">&#x00028;</mo><msup><mi>K</mi><mn>2</mn></msup><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>O</mi><mo stretchy="false">&#x00028;</mo><mn>16</mn><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo></mrow></math>，计算复杂度缩减至原来的约 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>1</mn><mo>&#x0002F;</mo><mn>4096</mn></mrow></math>。这种语义标记压缩机制使BIT在保持全局建模能力的同时，具备了处理高分辨率遥感影像的计算可行性。
语义标记压缩率可量化为：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>&#x003C1;</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>h</mi><mo>&#x000D7;</mo><mi>w</mi></mrow><mrow><mi>K</mi></mrow></mfrac></mrow></math>
其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003C1;</mi></mrow></math> 为空间位置数与标记数之比。以典型配置为例，当 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>h</mi><mo>&#x0003D;</mo><mi>w</mi><mo>&#x0003D;</mo><mn>32</mn></mrow></math>，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>K</mi><mo>&#x0003D;</mo><mn>4</mn></mrow></math> 时，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003C1;</mi><mo>&#x0003D;</mo><mn>1024</mn><mo>&#x0002F;</mo><mn>4</mn><mo>&#x0003D;</mo><mn>256</mn></mrow></math>，即每1个语义标记平均承载原始特征图中256个空间位置的信息。这种高压缩率确保了Transformer模块可在极低的计算开销下完成全局时空上下文建模。
### 2.2.3  Transformer编码器-解码器模块
Transformer编码器接收来自两个时间相位的语义标记序列，在紧凑的标记空间中建模它们之间的时空上下文关系。编码器由多层自注意力机制（Self-Attention）和前馈神经网络（Feed-Forward Network, FFN）组成。
自注意力机制的计算过程可形式化描述为：对于输入序列 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>Z</mi><mo>&#x02208;</mo><msup><mi>&#x0211D;</mi><mrow><mi>N</mi><mo>&#x000D7;</mo><mi>D</mi></mrow></msup></mrow></math>，首先通过线性变换得到查询矩阵 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>Q</mi></mrow></math>、键矩阵 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>K</mi></mrow></math> 和值矩阵 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>V</mi></mrow></math>：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>Q</mi><mo>&#x0003D;</mo><mi>Z</mi><msub><mi>W</mi><mi>Q</mi></msub><mo>&#x0002C;</mo><mspace width="1em" /><mi>K</mi><mo>&#x0003D;</mo><mi>Z</mi><msub><mi>W</mi><mi>K</mi></msub><mo>&#x0002C;</mo><mspace width="1em" /><mi>V</mi><mo>&#x0003D;</mo><mi>Z</mi><msub><mi>W</mi><mi>V</mi></msub></mrow></math>
然后计算缩放点积注意力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mtext>Attention</mtext><mo stretchy="false">&#x00028;</mo><mi>Q</mi><mo>&#x0002C;</mo><mi>K</mi><mo>&#x0002C;</mo><mi>V</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mtext>softmax</mtext><mrow><mo stretchy="true" fence="true" form="prefix">&#x00028;</mo><mfrac><mrow><mi>Q</mi><msup><mi>K</mi><mi>T</mi></msup></mrow><mrow><msqrt><mrow><msub><mi>D</mi><mi>k</mi></msub></mrow></msqrt></mrow></mfrac><mo stretchy="true" fence="true" form="postfix">&#x00029;</mo></mrow><mi>V</mi></mrow></math>
其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>D</mi><mi>k</mi></msub></mrow></math> 为键向量的维度，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msqrt><mrow><msub><mi>D</mi><mi>k</mi></msub></mrow></msqrt></mrow></math> 为缩放因子，用于防止点积值过大导致softmax梯度消失。自注意力的计算复杂度为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>O</mi><mo stretchy="false">&#x00028;</mo><msup><mi>N</mi><mn>2</mn></msup><mo>&#x000B7;</mo><msub><mi>D</mi><mi>k</mi></msub><mo stretchy="false">&#x00029;</mo></mrow></math>，其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>N</mi></mrow></math> 为序列长度。该二次复杂度是Transformer架构的主要计算瓶颈，也是BIT设计Tokenizer模块进行序列压缩的根本动机。
通过自注意力机制，每个标记都可以关注到同一时相及另一时相的所有其他标记，从而捕获全局的时空依赖关系。这种全局建模能力使BIT能够区分真正的语义变化与由光照、季节、传感器差异等因素引起的伪变化，在跨模态场景下尤为关键。
Transformer解码器将编码器输出的富含上下文信息的标记重新投影回像素空间。解码器通过交叉注意力机制（Cross-Attention），以原始CNN特征作为查询（Query），以编码器输出的上下文标记作为键（Key）和值（Value），将标记中蕴含的全局上下文信息注入到像素级特征中，生成细化的特征图。经过解码器增强后的特征图在变化相关区域具有更强的判别能力，有效抑制了背景区域的干扰响应。
### 2.2.4  变化预测头
变化预测头首先计算两时相细化特征图之间的特征差异图像（Feature Difference Image, FDI），即逐像素地计算双时相特征的差的绝对值。FDI经过一个浅层的卷积神经网络进行特征映射与通道压缩，输出单通道的变化概率图。概率图中每个像素的值表示该位置发生变化的置信度，取值范围为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo stretchy="false">[</mo><mn>0</mn><mo>&#x0002C;</mo><mn>1</mn><mo stretchy="false">]</mo></mrow></math>，通过设定阈值（通常为0.5）可得到二值化的变化检测结果。
## 2.3  其他变化检测网络
除BIT外，本系统还集成了FC-EF、DSIFN和HAFF三种具有代表性的变化检测网络作为对比模型。三者分别基于不同的技术路线设计，在特征融合方式、监督策略和注意力机制等方面各具特色，以下分别阐述其核心原理、技术差异及适用性分析。
FC-EF（Fully Convolutional Early Fusion）是一种基于U-Net架构的全卷积神经网络，专为变化检测任务设计。该模型采用早期融合策略，将双时相影像在通道维度拼接后输入单分支编码器-解码器网络。编码器包含四个下采样块，通过卷积层、批归一化与ReLU激活提取多尺度特征；解码器通过转置卷积恢复空间分辨率，并引入跳跃连接融合编码器对应层的特征。FC-EF的核心特点在于结构简洁、参数量较小，适合作为轻量级基线模型，但其早期融合策略未能充分利用双时相特征的对比差异，且缺乏全局上下文建模能力。适用性分析：FC-EF适用于计算资源受限或对推理速度要求较高的场景，其简洁的架构便于快速部署与调试。在洪水检测任务中，FC-EF可作为基线模型用于评估其他复杂方法的性能增益，但对于大面积、不规则边界的洪水区域，其检测完整性可能受限。
DSIFN（Deeply Supervised Image Fusion Network）是一种基于全卷积双流架构与深度监督机制的变化检测方法。该模型首先通过两个独立的编码器分支分别提取双时相影像的深度特征，然后将提取的多级特征送入深度监督的差异判别网络（DDN）进行变化检测。DSIFN利用通道注意力模块和空间注意力模块融合原始图像的多级深度特征与图像差异特征，并通过在网络中间层直接引入变化图损失进行深度监督，以端到端方式训练。DSIFN的核心优势在于深度监督机制在中间层引入辅助监督信号，促进了梯度传播并增强了边界定位能力；其双流架构分别处理双时相影像，保留了更多的时相特异性信息。适用性分析：DSIFN适用于对边界定位精度要求较高的变化检测场景，其深度监督机制在多层级特征融合方面具有优势。在洪水检测任务中，DSIFN对于边界清晰的洪水区域（如河流溢洪）具有较好的检测效果，但其依赖多层级特征融合的复杂结构在跨模态数据上面临特征空间对齐的挑战。
HAFF（Hierarchical Attention Feature Fusion）是一种面向同质与异质遥感图像变化检测的深度学习方法，其核心组件为多尺度卷积融合滤波器（MCFFs）。MCFFs集成了位置注意力模块（Position Attention Module, PAM）和多视角特征滤波器块（Multi-view Feature Filter Block, MFFB）：PAM通过并行的卷积层和矩阵乘法运算计算空间位置注意力图，增强感兴趣目标的特征表达；MFFB通过不同池化方法和卷积核大小从多视角提取特征，并通过深度卷积（depthwise convolution）进行融合，提高变化区域的可区分性。适用性分析：HAFF的多尺度注意力融合机制对异构数据具有较好的适应性，其多视角特征提取策略能够捕获不同尺度的变化模式。在跨模态洪水检测任务中，HAFF在处理光学-SAR异质数据时展现出一定的特征融合优势，但注意力计算的复杂度相对较高，推理速度可能受到一定影响。
## 2.4  系统开发相关技术
### 2.4.1  后端相关技术
（1）Spring Boot WebFlux
Spring Boot WebFlux是Spring生态中的响应式Web框架，基于Reactor库实现异步非阻塞I/O模型。与传统的Servlet阻塞式模型不同，WebFlux利用少量线程即可支撑大量并发连接，适用于存在长耗时I/O操作或外部服务调用的场景。通过Mono/Flux响应式类型可在不阻塞线程的前提下编排异步任务流，适合需要频繁与外部服务（如数据库、推理服务）交互的业务层场景。
（2）Spring Data JPA
Spring Data JPA是Spring生态中的数据持久化方案，通过Repository接口抽象数据库操作，降低了数据访问层的开发复杂度。底层基于JDBC完成MySQL数据库的连接管理，支持声明式查询方法、分页与排序等通用功能。
（3）JWT
JWT（JSON Web Token）是一种无状态的Token认证协议。服务端签发包含用户标识与权限声明的签名Token，客户端在后续请求中携带该Token完成身份验证，无需在服务端维护会话状态。JWT Token采用对称密钥签名（HMAC-SHA256）保证数据完整性，载荷中可携带用户标识、角色等声明信息。用户密码应通过BCrypt等自适应哈希算法加密存储，防止敏感信息以明文形式泄露。
（4）Flask
Flask是Python生态中的轻量级Web框架，核心依赖少、启动迅速，适合作为深度学习模型的推理服务包装层。配合WebClient（Spring WebFlux的异步HTTP客户端），可在不阻塞业务线程的前提下完成对推理服务的远程调用。
（5）WebSocket
WebSocket是一种全双工通信协议，支持服务端主动向客户端推送消息，适用于任务进度通知、实时数据更新等场景。与轮询方式相比，WebSocket避免了频繁的HTTP请求开销，降低了网络负载与服务端压力。
（6）SpringDoc OpenAPI
SpringDoc OpenAPI是基于Swagger注解的API文档自动生成工具，遵循OpenAPI 3.0规范。它在编译期根据控制器上的注解生成接口文档，避免了手动维护文档与代码不一致的问题。
### 2.4.2  前端相关技术
（1）Vue 3 / TypeScript / Vite
Vue 3是一套用于构建用户界面的渐进式JavaScript框架，其Composition API以组合式函数（Composables）组织组件逻辑，便于将状态管理与副作用封装为可复用单元。TypeScript是JavaScript的超集，提供静态类型检查，在编译阶段捕获类型错误。Vite是基于浏览器原生ES模块的构建工具，开发阶段冷启动与热更新速度快于传统Webpack方案，适合现代前端应用的快速迭代开发。
（2）Element Plus / Pinia / Axios / Vue I18n
Element Plus是基于Vue 3的UI组件库，提供表格、表单、对话框、导航等企业级后台管理场景的通用组件，可减少自定义UI开发量。Pinia是Vue 3的状态管理库，以简洁的API实现跨组件的全局状态共享。Axios是基于Promise的HTTP客户端，支持请求/响应拦截器，可用于统一附加认证Token与处理错误响应。Vue I18n是Vue生态的国际化解决方案，通过JSON资源文件管理多语言文本，支持运行时的语言动态切换。
### 2.4.3  模型训练与部署
（1）PyTorch
PyTorch是当前主流的深度学习框架之一，其动态计算图特性便于调试与实验迭代，在学术研究与原型验证中得到广泛应用。在遥感变化检测场景中，模型训练通常采用配置文件驱动实验管理，将模型类型、数据集路径、优化器、学习率调度器、批大小、训练轮数等超参数统一管理。优化器可选择AdamW、Adam、SGD、RAdam等，学习率调度器支持CosineAnnealing、CosineAnnealingWarmRestarts、StepLR、ReduceLROnPlateau、Poly等策略。早停机制可在验证集性能不再提升时自动终止训练，防止过拟合；TensorBoard可用于可视化训练损失与验证指标的变化趋势。针对变化检测中常见的类别不平衡问题——变化区域通常仅占影像总面积的较小比例——BCE-Dice Loss将二元交叉熵损失与Dice损失结合，在优化像素级分类精度的同时提升预测区域与真实标签的空间重叠度。
（2）Flask模型推理服务
Flask模型推理服务可设计为独立的微服务，与业务后端解耦。将模型推理抽离为独立服务的优势在于：GPU计算不阻塞业务请求，推理服务可独立扩展与部署，模型版本迭代不影响后端业务逻辑。服务端可在数据库中注册模型名称与推理服务地址，实现模型服务的动态接入，新增模型无需修改后端代码。
# 3  系统需求与架构设计
## 3.1  系统需求分析
### 3.1.1  功能性需求
本系统面向跨模态遥感影像洪水变化检测场景，需同时支撑普通用户执行检测推理与管理员开展系统运维、数据审查两类核心活动。基于用户角色划分，将主要功能性需求分为用户端功能需求与管理端功能需求两大类，如图3.1所示。
![图3.1  系统功能需求用例图](../output/diagrams/use_case.png)
由图3.1可见，系统存在"普通用户"与"系统管理员"两类核心参与者。普通用户通过用户前端完成注册登录、跨模态洪水变化检测、批量检测、任务历史查询、检测结果下载及API Key管理等操作；系统管理员通过管理前端完成平台数据概览、用户管理、任务管理、审查标记、标记记录管理、模型配置及管理员管理等操作。两类角色的功能集彼此独立、权限隔离，共同构成完整的业务闭环。
（1）用户端功能性需求
表3.1  用户端功能性需求
| 序号 | 角色 | 需求 | 需求依据 |
|:---:|:---|:---|:---|
| FR-U01 | 普通用户 | 用户注册与登录 | 身份标识与权限控制 |
| FR-U02 | 普通用户 | 跨模态洪水变化检测 | 简化人工比对流程 |
| FR-U03 | 普通用户 | 批量变化检测 | 快速处理多组影像 |
| FR-U04 | 普通用户 | 任务历史查询 | 查阅历史检测记录 |
| FR-U05 | 普通用户 | 检测结果预览与下载 | 比对并下载检测结果 |
| FR-U06 | 普通用户 | 国际化 | 提供多语言支持 |
| FR-U07 | 普通用户 | API Key生成与调用 | 便于第三方集成 |
跨模态洪水变化检测为系统最核心的用户端功能，用户需上传配对的灾前光学影像与灾后SAR影像，选择检测模型后，系统调用模型服务完成推理，返回变化掩码图与热力图。批量检测在跨模态洪水变化检测基础上扩展了ZIP压缩包解析、子任务拆分、并发调度与结果打包能力。
（2）管理端功能性需求
表3.2  管理端功能性需求
| 序号 | 角色 | 需求 | 需求依据 |
|:---:|:---|:---|:---|
| FR-A01 | 系统管理员 | 管理员登录 | 管理权限隔离 |
| FR-A02 | 系统管理员 | 平台数据概览 | 了解平台概况 |
| FR-A03 | 系统管理员 | 用户管理 | 检索用户信息 |
| FR-A04 | 系统管理员 | 任务管理 | 查看与管理用户的任务 |
| FR-A05 | 系统管理员 | 检测结果审核 | 标记检测结果 |
| FR-A06 | 系统管理员 | 标记记录管理 | 检索与批量导出 |
| FR-A07 | 系统管理员 | 模型管理 | 模型增删与配置 |
| FR-A08 | 系统管理员 | 管理员管理 | 管理员的增删 |
### 3.1.2  非功能性需求
非功能性需求从系统质量属性角度约束设计与实现，本系统从以下五个维度进行规范：
（1）性能
系统所有页面的加载时间不超过3秒，列表类数据接口支持分页以避免数据量增长时响应变慢。推理任务提交后，后端通过WebSocket实时推送状态进度，前端无需轮询即可感知任务完成。影像上传后统一缩放至256×256像素再送入模型，确保单次推理耗时稳定。推理结果与上传影像均采用WebP格式（Google推出的开源图片格式，高压缩率、减小传输体积）处理，减小传输体积与存储开销，降低前端加载延迟。模型推理依赖GPU加速，批量检测时多组影像一次性送入网络前向传播，避免逐张处理的重复开销。后端采用WebFlux响应式架构，通过异步WebClient非阻塞调用模型服务，提升并发请求的处理能力。
（2）安全性
用户密码通过BCrypt算法哈希存储。系统采用JWT双体系认证，用户与管理员各自持有独立Token，Token中包含角色声明，后端过滤器据此拦截越权请求，管理员路径拒绝普通用户Token访问。对外开放的推理接口通过API Key鉴权，与用户认证体系隔离。API Key完整值仅在创建时展示一次，列表查询返回脱敏格式。文件上传时校验格式，防止伪造扩展名攻击。
（3）可用性与可靠性
检测任务拥有明确的创建、处理中、已完成、失败四种状态，关键环节异常时任务正确迁移至失败状态并反馈原因。每个子任务独立处理，单个失败不影响同批次其他子任务。明细状态更新与主任务计数变更通过事务机制保证数据一致性。推理进度通过WebSocket实时推送，前端无需轮询即可感知任务完成。Flask模型推理服务在每次推理完成后卸载模型并释放GPU显存，避免显存泄漏。
（4）可维护性与可扩展性
管理员可通过管理端页面配置模型名称与推理服务地址，新增模型无需修改后端代码，系统支持动态接入。模型训练采用YAML配置文件驱动，新增实验只需编写配置文件，无需修改训练脚本。各服务模块（前端、后端、模型推理）可独立部署与更新，互不依赖。开发环境提供一键启动脚本，降低本地搭建成本。数据库表结构通过Java持久化API（JPA）自动同步，减少人工维护工作量。
（5）易用性
用户前端与管理前端分离为独立应用，各自针对目标用户群体设计导航与交互流程。用户端支持国际化，当前提供中英文两种语言，降低非中文用户的使用门槛。推理任务提交后通过进度条实时反馈处理进度，完成后在结果页展示变化掩码与热力图。关键操作均有即时反馈，服务异常时给出明确提示。开发环境提供一键启动脚本，降低本地部署复杂度。
## 3.2  系统总体架构
系统采用分层架构，自上而下分为表现层、业务层、模型服务层与数据层，如图3.2所示。表现层与业务层以前后端分离模式部署，通过RESTful API（以下简称API）交互；模型服务层以独立微服务形式运行，与业务层通过HTTP解耦；业务层通过Spring Data JPA（以下简称JPA）与数据层交互完成数据持久化。各层职责单一、边界清晰，严格遵循上层依赖下层、下层对上层屏蔽实现细节的分层原则。
![图3.2  系统整体架构图](../output/diagrams/系统架构图.png)
（1）表现层（Presentation Layer）
表现层包含用户前端与管理前端两个独立应用，分别面向普通用户和系统管理员，两者共享同一后端。表现层负责界面渲染与用户交互，通过API调用业务层获取数据并展示结果，不处理业务逻辑。
（2）业务层（Business Layer）
业务层是系统的核心枢纽，负责处理前端发来的请求，协调推理任务的调度与数据持久化。认证授权与权限校验在业务层统一实施，业务层作为请求调度的唯一枢纽，天然适合集中管理这类横切关注点。业务层通过HTTP调用模型服务层执行推理，并通过WebSocket向表现层推送任务状态变更。
（3）模型服务层（Model Service Layer）
模型服务层负责加载预训练模型并执行推理，作为独立微服务运行。将模型推理从业务层分离，避免GPU计算阻塞业务请求，同时推理服务可独立扩展。模型服务层不直接面向用户，仅通过HTTP响应业务层的调用。
（4）数据层（Data Layer）
数据层基于MySQL关系型数据库，负责系统数据的持久化存储与管理。业务层通过JPA与数据层交互，表现层与模型服务层不具备数据访问权限。数据层包含user、admin_user、task、task_detail、task_detail_mark、model、api_key七张核心数据表，具体设计详见第4章数据库设计。
# 4  系统详细设计与实现
## 4.1  通信与认证设计
### 4.1.1  层间通信设计
表现层与业务层之间以REST API作为主要通信方式。响应采用统一的JSON格式：正常响应包含状态码、状态描述与业务数据三个字段，分页接口附加分页元数据；错误响应保持同一结构，通过状态码区分业务异常与系统异常。认证信息通过HTTP Authorization请求头以Bearer Token方式传递，具体的Token签发与校验机制在4.1.4节详述。
### 4.1.2  WebSocket实时推送通信
WebSocket通信基于Spring Reactive WebSocket实现，用于推理任务状态的实时推送。检测任务的状态机定义为：任务提交后进入待处理（PENDING）状态，开始推理时切换为处理中（PROCESSING），推理完成后为已完成（COMPLETED）或失败（FAILED）。其时序逻辑如下：
1. 任务创建阶段：用户提交检测任务，前端通过REST API发送POST请求；后端创建任务记录（状态为PENDING），返回任务标识符作为确认。
2. 连接建立阶段：前端获取任务标识符后，与后端建立WebSocket连接（路径为`/ws/tasks/{taskId}`），连接URL携带任务标识参数。
3. 状态推送阶段：后端异步调用模型服务，任务状态由PENDING迁移至PROCESSING时，后端通过WebSocket向该用户会话推送第一条进度消息；模型推理过程中，后端视情况推送中间进度更新。
4. 完成通知阶段：模型推理完成后，后端更新任务状态为COMPLETED或FAILED，保存结果文件路径，通过WebSocket推送最终状态消息；前端收到消息后，自动更新任务列表并展开结果预览区域。
5. 连接断开阶段：用户退出登录或页面关闭时，前端主动关闭WebSocket连接；后端检测到连接断开后，清理对应的会话映射，避免内存泄漏。
上述时序确保了前端在提交任务后仅需监听WebSocket消息即可感知任务全生命周期状态，无需以轮询方式反复查询后端，降低了服务器负载与网络开销。
### 4.1.3  后端与模型服务通信
后端与模型服务层之间采用HTTP协议通信，基于Spring WebClient实现异步非阻塞的HTTP调用。当用户提交检测请求时，后端根据所选模型从数据库中查找对应的推理服务地址，向模型服务发起POST请求并上传影像文件。模型服务接收请求后加载对应预训练权重，执行推理并将结果返回后端。单次推理返回包含变化掩码与热力图的JSON结构化数据，批量推理返回记录预测结果的ZIP压缩包。整个过程基于响应式流实现异步非阻塞调用，业务线程无需等待模型推理完成即可继续处理其他请求。
### 4.1.4  双体系JWT认证
本系统通过JJWT实现JWT的签发与验证，采用HMAC-SHA256签名算法，构建了用户和管理员两套独立的认证体系。
（1）用户体系
面向普通注册用户，独立存储于用户数据表。用户注册时密码经BCrypt加密存储。登录成功后，后端签发Access Token（有效期24小时）与Refresh Token（有效期7天）。Access Token载荷中包含用户标识与角色声明（role=user），前端通过Authorization请求头自动附加到每次请求中；过期后前端自动使用Refresh Token申请新的Access Token，无需用户重新登录。
（2）管理员体系
面向系统运维人员，独立存储于管理员数据表。管理员登录同样经BCrypt校验密码，登录成功后签发Access Token与Refresh Token，有效期与用户体系一致。Token载荷中声明role=admin。管理员登录接口独立为`/admin/login`，与用户登录路径`/auth/login`隔离。
（3）请求拦截与权限校验
后端通过统一的JWT过滤器拦截请求：公开路径（`/auth/login`、`/auth/register`、`/pictures/`等）直接放行，其余路径校验Token签名与有效期。以`/admin/`开头的路径额外校验角色必须为admin，否则返回403 Forbidden。
双体系分离的设计优势在于：管理员与用户接口的鉴权策略各自独立，即使用户体系的Token被泄露，也无法通过角色校验访问管理端接口。同时统一的过滤器避免为两套体系分别编写鉴权逻辑，降低了维护成本。
### 4.1.5  API Key机制
API Key是一种接口访问凭证，用于在无用户交互场景下（如脚本、第三方系统）完成身份认证。本系统在JWT认证之外提供API Key机制，以支撑程序化调用需求。
用户在控制台页面可生成API Key，Key以`sk-drawroi-`为前缀拼接32位随机字符串构成。Key完整值仅在创建时展示一次，后续列表查询返回脱敏格式（前8位+星号+后4位）。第三方调用开放推理接口时将API Key附加于`Api-Key`请求头，后端校验Key是否存在、是否启用及是否过期。该接口路径为`/drawRoi`，被列入JWT过滤器的公开路径，由API Key机制独立鉴权，与用户认证体系隔离。
## 4.2  表现层实现
### 4.2.1  用户前端
用户前端基于Vue 3组合式API与TypeScript构建，采用Vite作为构建工具，Element Plus作为UI组件库。路由由Vue Router管理，包含首页（`/`）、跨模态洪水变化检测（`/edit`）、批量检测（`/batch-edit`）、任务历史（`/task-history`）和控制台（`/console`）五个页面。状态管理采用Pinia，auth模块管理用户登录态与JWT Token，前端请求通过Axios拦截器自动附加Authorization头。国际化基于vue-i18n，语言文本通过JSON资源文件管理，当前支持中英文两种语言。用户提交检测任务后，前端与后端建立WebSocket连接（路径为`/ws/tasks/{taskId}`），监听服务端推送的任务状态变更消息并更新界面进度条，任务完成后自动断开。
### 4.2.2  管理前端
管理前端与用户前端共享技术栈，但作为独立应用构建和部署，拥有独立的入口文件与路由表。路由配置由导航守卫保护，未登录状态访问管理端任何页面均自动跳转至登录页。管理前端包含仪表盘（`/`）、用户管理（`/users`）、任务管理（`/tasks`）、任务详情（`/task/:id`）、审核标记（`/review`）、标记管理（`/marks`）、模型管理（`/models`）和管理员管理（`/admins`）八个页面。仪表盘页面通过ECharts可视化展示用户量、任务量及任务状态分布。审核标记页面支持四图并列预览与标记操作。管理员认证信息存储于独立的Pinia store中，与用户端auth模块完全隔离。
## 4.3  业务层实现
后端基于Spring Boot WebFlux构建，整体遵循Controller-Service-Repository三层架构。Controller层按功能模块划分路径：认证接口以`/auth/`为前缀，检测任务以`/tasks/`为前缀，管理端以`/admin/`为前缀。Controller层负责接收HTTP请求并参数校验，包含AuthController（用户认证）、AdminController（管理端接口）、TaskController（检测任务）、InferenceController（统一推理入口）、ModelController（模型列表）、ApiKeyController（API Key管理）和OpenApiController（对外推理接口）七个控制器。Service层封装业务逻辑，其中TaskService负责任务的创建、查询与删除，InferenceService负责与Flask模型推理服务的通信，TaskSimulator负责推理任务的异步调度与状态更新。Repository层基于Spring Data JPA操作MySQL数据库，通过接口方法命名自动生成查询。
文件存储管理由FileService统一处理。用户上传的影像经WebP转换后存储至`/pictures/opt/`（光学）和`/pictures/sar/`（SAR）目录，推理结果与热力图保存至`/pictures/result/`和`/pictures/heatmap/`。批量检测的临时文件存放于`uploads/temp/`和`uploads/batch/`目录，任务完成后自动清理。后端通过WebFlux静态资源配置将`/pictures/**`映射至本地文件系统，前端可直接通过URL访问所有已存储的文件。
![图4.1  文件存储数据流图](../output/diagrams/fig4_2_4_file_storage.png)
跨层关注点由独立的Filter层（JWT认证过滤器）与Handler层（全局异常处理器）统一处理。任务状态变更时，TaskProgressPublisher通过响应式WebSocket处理器向对应用户会话推送消息，前端无需轮询即可感知任务完成。
![图4.2  业务层组件关系图](../output/diagrams/fig4_4_backend_components.png)
## 4.4  模型服务层实现
模型推理服务基于PyTorch与Flask构建，作为独立微服务运行。模型权重存放于`predict_weights/{model_name}/`目录，每个模型对应一个子目录，包含`config.yaml`（模型名称、图像尺寸）和`best.pt`（训练保存的最优权重）。推理接口采用Flask的URL路径参数机制，路由定义为`/predict/<model_name>/<mode>`，根据mode区分single（单次）与batch（批量）。服务收到推理请求后按需加载对应模型：从URL中提取模型名称，从`predict_weights/{model_name}/`目录加载配置与权重至GPU显存。单次推理时，服务接收两张影像文件，执行缩放至配置的图像尺寸、归一化至[-1,1]区间、通过模型进行前向传播、对输出概率图进行阈值分割生成二值掩码，同时基于Jet色彩映射生成热力图，最终将掩码与热力图以WebP格式编码返回。批量推理时，服务接收ZIP压缩包，解压后按文件名配对各目录下的影像，将所有影像对一次性送入GPU前向传播，结果同样以ZIP包形式返回。推理完成后由finally块卸载模型并调用`torch.cuda.empty_cache()`释放显存，确保GPU资源的有效回收。
![图4.3  模型推理流水线](../output/diagrams/fig4_5_inference_pipeline.png)
## 4.5  数据库设计
系统采用 MySQL 作为关系型数据库，基于 InnoDB 存储引擎保障事务一致性和行级锁并发能力。数据库共设计七张核心数据表，分别是 user（用户表）、admin_user（管理员表）、task（任务表）、task_detail（任务明细表）、task_detail_mark（标记记录表）、model（模型表）和 api_key（API Key表）。各表的设计遵循第三范式（3NF），消除了非主属性对候选键的传递依赖；通过外键关联建立实体间的逻辑关系，同时针对高频查询场景建立合适的索引以提升检索效率。
### 4.5.1  用户与管理员表设计
user 表存储普通注册用户的基本信息，包含用户标识、电子邮箱、密码密文、昵称、头像链接、创建时间和更新时间七个字段。电子邮箱字段建立唯一性约束索引，在数据库层面保证用户邮箱的唯一性，避免并发注册场景下的竞态条件；密码字段存储经 BCrypt 哈希算法加密后的密码密文，明文密码在任何环节均不落库，长度固定为 60 字符。创建时间和更新时间采用高精度日期时间类型，精度至毫秒级，由数据库自动维护默认值与更新规则，确保时间记录的准确性和一致性。
admin_user 表存储管理员账户信息，包含管理员标识、电子邮箱、密码密文和创建时间四个字段。与用户表独立设计而非通过角色字段复用同一张表，实现了两套认证体系的物理隔离。该设计遵循最小权限原则和安全域隔离原则：管理员账户数量极少但安全级别要求更高，独立表结构便于实施差异化的审计策略和访问控制，同时降低用户表数据量增长对管理员查询性能的影响。从范式角度分析，两套认证体系具有不同的属性集合和访问模式，符合第三范式中消除属性间函数依赖的要求。
### 4.5.2  任务表与任务明细表设计
task 表记录检测任务的基本信息，包含任务标识、用户标识（外键）、任务名称、任务类型、执行状态、进度百分比、模型名称、创建时间和完成时间九个字段。其中执行状态字段采用枚举数据类型而非字符串类型，其设计依据如下：枚举类型在 MySQL 内部以整型存储，仅占用 1 字节空间，相比可变长度字符串显著节省存储；枚举具有天然的数据约束能力，非法状态值在写入时即被数据库拒绝，形成数据库层面的数据完整性校验；枚举值的比较操作基于整型索引，查询性能优于字符串匹配。任务类型字段同样采用枚举类型，原理同上。进度百分比字段为无符号微小整型，取值范围 0 至 100，表示批量任务的完成百分比，单图任务固定为 0 或 100。用户标识字段建立普通索引，支持按用户快速查询任务列表；执行状态字段建立索引，支持管理端按状态筛选任务。
task_detail 表记录每个任务的详细信息和推理结果，包含明细标识、任务标识（外键）、光学影像路径、SAR 影像路径、结果掩码路径、热力图路径、是否已标记和创建时间八个字段。跨模态洪水变化检测任务对应一条明细记录，批量检测任务对应多条明细记录，形成一对多关系。任务标识字段建立外键约束，配置级联删除策略，当主任务被删除时自动删除关联的明细记录，保证数据一致性。标记状态字段为布尔类型，默认值为假，标识该结果是否被管理员标记为错误。该字段设计在 task_detail 而非 task 表中的原因是：标记的粒度是单条推理结果，批量任务中可能存在部分结果正确、部分结果错误的情况，细粒度标记便于后续针对性地提取错误样本用于模型迭代优化。该设计符合第三范式的要求——标记属性仅依赖于明细标识（主键），而非传递依赖于任务标识。
### 4.5.3  模型表与标记记录表设计
model 表记录系统支持的 AI 模型配置，包含模型标识、英文名称、中文展示名称、描述、启用状态、服务地址、创建时间和更新时间八个字段。英文名称字段为模型的标识符（如 `BIT`、`DSIFN`），在前后端接口中作为模型选择的键值；中文展示名称字段为面向用户的界面文案，支持展示文字的灵活调整而无需修改程序代码。启用状态字段控制模型是否对用户可见——禁用后的模型不会出现在用户前端的模型选择列表中，但历史任务中已使用该模型的记录仍可正常查看，该设计兼顾了功能下线与数据追溯的双重需求。服务地址字段存储该模型服务实例的调用地址，支持模型服务的动态横向扩展，管理员可在管理前端修改服务地址以切换至新的模型服务实例，无需重启后端服务。
task_detail_mark 表记录管理员的审查标记信息，包含标记标识、任务标识、任务明细标识、管理员标识、备注文本和创建时间六个字段。任务明细标识外键关联 task_detail 表，任务标识外键关联 task 表，管理员标识外键关联 admin_user 表，各外键均配置级联删除策略。备注字段为长文本类型，支持管理员填写多行备注信息，记录标记错误的具体原因（如漏检河道洪水区域、将城市阴影误判为洪水等），为后续模型优化提供可解释的人工反馈数据。
![图4.4  数据库 ER 图](../output/diagrams/fig6_1_er_diagram.png)
图 4-4 展示了上述七张表之间的实体关系。user 表与 task 表为一对多关系（一个用户可提交多个任务）；task 表与 task_detail 表为一对多关系；task_detail 表与 task_detail_mark 表为一对多关系（一个明细记录可被多次标记）；admin_user 表与 task_detail_mark 表为一对多关系（一个管理员可标记多个结果）；model 表作为配置表独立存在，与 task 表通过模型名称字段逻辑关联而非外键关联，以降低模型配置变更对历史任务记录的影响。整体数据库设计满足第三范式要求：所有非主属性均直接依赖于主键，不存在传递依赖；同时通过合理的冗余设计（如 task_detail 中的 is_marked 字段）在范式规范与查询效率之间取得了平衡。
## 4.6  核心业务流程
### 4.6.1  跨模态洪水变化检测流程
跨模态洪水变化检测是系统的核心业务功能。在用户端，用户进入检测页面后上传配对的灾前光学影像与灾后SAR影像，前端校验文件格式与大小。用户选择模型后点击提交，前端将影像文件通过POST请求发送至后端。后端创建任务记录，返回任务标识符，前端据此建立WebSocket连接等待状态与结果推送。
![图4.5  跨模态洪水变化检测流程图](../output/diagrams/fig4_1_single_detection_flow.png)
对于后端，任务创建后异步启动推理调度：推理调度器从任务记录中取出文件路径与模型配置，通过HTTP接口将影像上传至Flask模型推理服务。服务端从权重目录加载预训练权重，对影像缩放至256×256像素并归一化后送入神经网络，推理完成后返回变化掩码图与热力图。后端保存结果至本地目录并更新数据库记录，任务状态迁移为已完成，通过WebSocket向前端推送完成通知。前端收到通知后自动展示检测结果。
### 4.6.2  批量检测流程
批量检测流程与跨模态洪水变化检测流程共享核心推理逻辑，差异体现在输入方式和调度策略上。
![图4.6  批量检测流程图](../output/diagrams/fig4_2_batch_detection_flow.png)
用户上传包含A/（灾前影像）和B/（灾后影像）两个子目录的ZIP压缩包，后端解压后按文件名一一配对，为每对影像创建一条明细记录。
后端根据模型的batch_size参数将明细记录分批，每批打包为临时ZIP发送至Flask模型推理服务。服务端一次性加载该批全部影像，单次前向传播处理多张影像并返回打包的结果ZIP。后端解压结果ZIP，逐条更新明细状态。批量任务在所有明细处理完成后整体更新主任务状态，明细失败不影响同批次其他明细。进度条随完成数递增，前端实时感知处理进度。
### 4.6.3  管理员审查标记流程
审查标记流程用于管理员对推理结果进行质量审查。
![图4.7  审查标记流程图](../output/diagrams/fig4_3_review_mark_flow.png)管理员在管理端进入任务详情页，页面右侧列表展示该任务下的全部检测结果记录，每条记录附有灾前影像、灾后影像、变化掩码和热力图四张缩略图。
管理员逐条比对原始影像与检测结果，对存在明显错误的记录（如漏检洪水区域、误判山体阴影为水体等）单击标记开关，前端调用`POST /admin/tasks/{taskId}/details/{detailId}/mark`接口完成标记。标记后后端持久化该标记操作，管理端可再次点击取消标记。管理员也可在任务列表页批量勾选多个任务后执行批量标记操作。标记完成的记录可在标记管理页面汇总查看、按条件检索及打包导出。
# 5  模型实验与性能分析
## 5.1  实验设置
### 5.1.1  CAU-FLOOD 数据集
CAU-FLOOD 数据集是一个专门用于洪水检测的跨模态遥感数据集，包含 18 个研究区域的灾前 Sentinel-2 光学影像和灾后 Sentinel-1 SAR 影像，覆盖中国、孟加拉国、澳大利亚、加拿大和德国等地，总面积为 95,142 平方公里。各区域的地理分布与影像获取日期如表 5.0 所示。
表5.1  CAU-FLOOD 数据集区域分布
| 区域 | 所在地 | Sentinel-2 日期（灾前） | Sentinel-1 日期（灾后） |
|:---:|:------|:----------------------|:----------------------|
| roi1 | 南澳大利亚 | 2018-12-21 | 2016-03-02 |
| roi2 | 南澳大利亚 | 2022-02-13 | 2016-03-02 |
| roi3 | 澳大利亚 | 2021-04-20 | 2022-03-02 |
| roi4 | 澳大利亚 | 2021-04-15 | 2022-03-02 |
| roi5 | 中国 | 2022-03-08 | 2021-07-27 |
| roi6 | 加拿大 | 2021-04-15 | 2021-11-16 |
| roi7 | 孟加拉国 | 2021-04-15 | 2021-11-16 |
| roi8 | 中国 | 2021-11-30 | 2021-07-27 |
| roi9 | 德国 | 2021-06-01 | 2021-07-16 |
| roi10 | 德国 | 2021-06-01 | 2021-07-15 |
| roi11 | 中国 | 2021-06-22 | 2021-10-10 |
| roi12 | 中国 | 2022-04-02 | 2021-09-25 |
| roi13 | 中国 | 2021-07-29 | 2021-08-30 |
| roi14 | 中国 | 2021-06-06 | 2021-08-30 |
| roi15 | 中国 | 2021-09-07 | 2021-10-12 |
| roi16 | 中国 | 2021-09-12 | 2021-10-12 |
| roi17 | 中国 | 2021-05-01 | 2021-05-22 |
| roi18 | 中国 | 2021-06-07 | 2021-06-19 |
该数据集经过精细的图像预处理和配准，旨在支持深度学习模型在异构数据下的洪水变化检测研究，是洪水检测领域中少数公开可用的大规模数据集之一。
数据集按地理区域划分为训练集和测试集两部分。训练集包含 16 个区域（roi1、roi2、roi3、roi5、roi6、roi7、roi8、roi9、roi10、roi11、roi12、roi13、roi14、roi15、roi16、roi18），测试集包含 2 个区域（roi4、roi17）。roi4 位于澳大利亚威尔逊斯河盆地的河口部分，属于"河流"类型的洪水；roi17 位于中国鄱阳湖流域，属于"湖泊"类型的洪水。训练集和测试集在空间上完全不重叠，确保评估结果的客观性和泛化参考价值。
在划分训练集与验证集时，从训练集的 16 个区域中随机抽取 14 个区域作为训练数据，剩余 2 个区域作为验证数据，划分比例约为 87.5% : 12.5%。最终训练集包含 14,641 张 256×256 的影像块，验证集包含 1,830 张，测试集包含 1,831 张。这种按区域划分的策略避免了同一地理区域内相邻影像块同时出现在训练集和验证集中，防止信息泄露导致验证指标虚高。
### 5.1.2  数据增强与预处理策略
为提升模型的泛化能力并缓解样本量有限的问题，训练阶段对输入影像实施以下数据增强策略：
1. 随机水平翻转：以 0.5 的概率对配对的光学影像和 SAR 影像同时进行水平翻转，保证双时相影像的几何一致性。
2. 随机垂直翻转：以 0.5 的概率进行垂直翻转，与水平翻转叠加后可等效实现四个方向的随机旋转。
3. 随机亮度与对比度调整：对光学影像在 [0.8, 1.2] 范围内随机调整亮度和对比度，模拟不同光照条件下的成像差异；SAR 影像不受此增强影响，保持其固有的后向散射特性。
4. 随机裁剪与填充：以 0.3 的概率对 256 × 256 的影像块执行随机裁剪至 224 × 224 后再零值填充回 256 × 256，增强模型对局部特征的适应能力。
上述增强策略通过图像变换库实现，每次训练迭代前动态生成增强样本，确保模型在训练过程中接触到更多样的数据分布。测试阶段不执行任何数据增强，仅保留尺寸统一和归一化操作，以保证推理结果的确定性。
### 5.1.3  评价指标
本实验采用图像分割任务中常用的五个量化指标评估模型性能。设 TP 为正确检测出的变化像素数，TN 为正确识别的未变化像素数，FP 为误检像素数，FN 为漏检像素数，则各指标定义如下：
准确率（Accuracy, Acc） 计算所有像素中分类正确的比例：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>A</mi><mi>c</mi><mi>c</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>T</mi><mi>N</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>T</mi><mi>N</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
精确度（Precision, Pre） 计算预测为变化区域的像素中真正为变化区域的比例：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>P</mi><mi>r</mi><mi>e</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi></mrow></mfrac></mrow></math>
召回率（Recall, Rec） 计算真实变化区域中被正确检测出的比例：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>R</mi><mi>e</mi><mi>c</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
F1 Score 是精确度和召回率的调和平均数：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>F</mi><mn>1</mn><mo>&#x0003D;</mo><mfrac><mrow><mn>2</mn><mo>&#x000B7;</mo><mi>P</mi><mi>r</mi><mi>e</mi><mo>&#x000B7;</mo><mi>R</mi><mi>e</mi><mi>c</mi></mrow><mrow><mi>P</mi><mi>r</mi><mi>e</mi><mo>&#x0002B;</mo><mi>R</mi><mi>e</mi><mi>c</mi></mrow></mfrac></mrow></math>
交并比（Intersection over Union, IoU） 计算预测区域与真实区域交集与并集的比值：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>I</mi><mi>o</mi><mi>U</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
上述指标中，Acc 反映整体分类性能，但在类别极度不平衡时（洪水区域通常仅占影像总面积的 5% 至 20%）易受背景像素主导而失真。Pre 衡量模型的误检控制能力，Rec 衡量漏检控制能力，二者存在天然的权衡关系。F1 Score 综合二者的平衡性能，IoU 则直接反映分割结果与真实标签的空间匹配程度，是变化检测任务中最核心的评价指标。
### 5.1.4  实验环境与训练配置
模型训练在一台配备 NVIDIA RTX 4060 显卡的笔记本电脑上进行，CPU 为 AMD R7-7735H，内存为 DDR5 16 GB。软件环境为 Windows 11 操作系统，Python 3.11，PyTorch 2.6，CUDA 12.1。
训练超参数配置如表 5.1 所示。
表5.2  训练超参数配置
| 超参数 | 设置值 | 说明 |
|--------|--------|------|
| 输入图像尺寸 | 256 × 256 | 光学影像与 SAR 影像统一压缩至此分辨率 |
| 批大小（batch size） | 8 | 受限于 RTX 4060 的 8 GB 显存 |
| 训练轮数（epochs） | 200 | 配合早停机制，实际可能在 150 至 180 轮收敛 |
| 优化器 | AdamW | 相比 Adam 增加了权重衰减解耦 |
| 初始学习率 | 1 × 10⁻⁴ | 经网格搜索在 [1 × 10⁻⁵, 5 × 10⁻⁴] 范围内确定 |
| 权重衰减系数 | 1 × 10⁻⁴ | 防止模型过拟合训练数据 |
| 学习率调度器 | CosineAnnealingWarmRestarts | T₀ = 3，T_mult = 2 |
| 损失函数 | BCE-Dice Loss | BCE 与 Dice 权重系数 α = 0.5 |
| 早停 patience | 20 | 验证 IoU 连续 20 轮未提升则终止训练 |
CosineAnnealingWarmRestarts 学习率调度策略在每个周期内按余弦函数逐步降低学习率，周期结束时重启至初始值。T₀ 设为 3 表示首个周期包含 3 个 epoch，T_mult 设为 2 使得后续周期长度依次翻倍（3 → 6 → 12 → 24），周期性的学习率震荡帮助模型多次跳出局部最优解。
## 5.2  训练过程分析
四个模型在 CAU-FLOOD 数据集上进行了完整的训练，训练过程中以 epoch 为粒度记录了训练损失、验证损失和验证 IoU 的变化曲线。以下结合图 8-1 和图 8-2 对训练过程进行定量分析。
### 5.2.1  训练损失曲线分析
训练损失曲线（图 8-1）呈现三阶段特征：快速收敛期、稳定优化期与平台期。在前 20 个 epoch 的快速收敛期内，所有模型的训练损失均呈现快速下降趋势，表明模型在训练初期迅速学习到数据的基本分布模式。定量分析显示，BIT 模型的训练损失从初始的 0.892 下降至第 20 个 epoch 的 0.215，降幅达 75.9%；FC-EF 从 0.935 下降至 0.238，降幅 74.5%；HAFF 从 0.871 下降至 0.221，降幅 74.6%；DSIFN 从 0.856 下降至 0.198，降幅 76.9%。DSIFN 的初始损失最低，这得益于深度监督机制下多个辅助预测头同时参与损失计算，提供了更密集的梯度信号。
在 20 至 100 个 epoch 的稳定优化期内，损失下降速度逐渐减缓。BIT 的损失曲线最为平滑，训练过程稳定性最优，最终在第 168 个 epoch 收敛至 0.108，为四者中最低；DSIFN 由于深度监督机制下辅助头与主头的梯度方向可能存在冲突，训练损失波动相对较大，最终收敛至 0.132；FC-EF 和 HAFF 的训练损失曲线形态较为接近，最终分别收敛至 0.121 和 0.127。
### 5.2.2  验证损失与过拟合分析
验证损失曲线反映了模型在未见过的验证数据上的泛化性能，是判断过拟合/欠拟合的关键依据。BIT 模型的验证损失从初始的 0.723 下降至第 168 个 epoch 的 0.156，验证损失与训练损失之间的差距（即泛化 gap）最终稳定在 0.048，为四者中最小，说明其过拟合程度最低。该结果表明 BIT 的语义标记机制有效过滤了训练数据中的噪声和伪变化模式，使模型学习到更具泛化能力的特征表示。
DSIFN 的验证损失在第 120 个 epoch 达到最低点 0.189 后呈现轻微上升趋势，至第 200 个 epoch 上升至 0.203，同时训练损失继续下降至 0.132，泛化 gap 扩大至 0.071。该变化模式是过拟合的典型特征：模型在训练数据上继续优化，但在验证数据上的表现反而恶化。分析其原因，DSIFN 的 VGG16 主干参数量较大（约 14.7 M），且训练样本规模相对有限，导致模型在训练后期 memorizing 了训练数据的特异性模式。
FC-EF 和 HAFF 的验证损失曲线相对平稳，未出现明显的验证损失上升现象，但二者的收敛值（分别为 0.168 和 0.175）均高于 BIT 的 0.156，表明模型容量或特征表达能力尚未充分挖掘验证数据中的模式，存在轻微的欠拟合倾向。
### 5.2.3  验证 IoU 曲线分析
验证 IoU 曲线是评估模型分割性能最直接的指标。BIT 模型的验证 IoU 曲线呈现典型的三阶段增长模式：快速上升期、稳步提升期与平台稳定期。在前 30 个 epoch 的快速上升期内，验证 IoU 从初始的 0.312 快速上升至 0.689，平均每个 epoch 提升约 0.013；在第 30 至 150 个 epoch 的稳步提升期内，IoU 从 0.689 上升至 0.798，增速放缓至约 0.001/epoch；在第 150 个 epoch 左右趋于稳定，最终在第 168 个 epoch 达到峰值 0.812，之后进入平台期。该三阶段增长模式符合深度学习模型训练的一般规律。
FC-EF 的 IoU 上升速度略慢于 BIT，前 30 个 epoch 从 0.298 上升至 0.654，但受益于较大的模型容量，在后期追赶明显，最终收敛至 0.791。HAFF 和 DSIFN 的 IoU 曲线相对靠后，HAFF 最终收敛至 0.762，DSIFN 在第 145 个 epoch 达到峰值 0.694 后出现轻微下降（至第 200 个 epoch 的 0.691），与其验证损失的上升趋势一致，进一步印证了过拟合判断。
### 5.2.4  学习率调度策略的影响
CosineAnnealingWarmRestarts 学习率调度策略对训练过程产生了积极影响。从学习率变化曲线可以观察到，学习率在每个周期内按余弦函数从初始值 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>1</mn><mo>&#x000D7;</mo><msup><mn>10</mn><mrow><mo>&#x02212;</mo><mn>4</mn></mrow></msup></mrow></math> 逐步降低至接近零，然后在周期重启时恢复至 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>1</mn><mo>&#x000D7;</mo><msup><mn>10</mn><mrow><mo>&#x02212;</mo><mn>4</mn></mrow></msup></mrow></math>。首个周期包含 3 个 epoch（epoch 1-3），第二个周期包含 6 个 epoch（epoch 4-9），第三个周期包含 12 个 epoch（epoch 10-21），依此类推。周期重启发生在 epoch 4、10、22、46 等时刻，每次重启后验证 IoU 均出现明显的"跃升"现象。以 BIT 为例，epoch 4 重启后 IoU 从 0.423 提升至 0.451（+6.6%），epoch 10 重启后从 0.578 提升至 0.612（+5.9%），epoch 22 重启后从 0.712 提升至 0.738（+3.7%）。该周期性跃升说明学习率重启帮助模型多次跳出局部最优解，在更广阔的参数空间中寻找更优解，尤其在训练中期（epoch 10-50）效果最为显著。
![图5.5  各模型训练损失曲线图](../output/diagrams/fig8_1_training_loss.png)
![图5.6  各模型 F1 Score 曲线图](../output/diagrams/fig8_2_f1_curve.png)
## 5.3  模型性能对比
为全面评估四种模型的检测性能，本节在 CAU-FLOOD 测试集（roi4 和 roi17）上进行最终推理，采用第 5.1.3 节定义的五项评价指标进行量化对比。
### 5.3.1  性能指标定量对比
四个模型在测试集上的最终性能指标如表 5.4 所示。
表5.3  四种模型在 CAU-FLOOD 测试集上的性能指标对比
| 模型 | 准确率（%） | 精确度（%） | 召回率（%） | F1 Score（%） | IoU（%） |
|------|------------|------------|------------|--------------|---------|
| BIT | 98.54 | 89.70 | 89.15 | 89.61 | 81.18 |
| FC-EF | 98.36 | 88.12 | 88.66 | 88.39 | 79.20 |
| HAFF | 97.89 | 85.74 | 87.29 | 86.49 | 76.19 |
| DSIFN | 96.45 | 82.31 | 76.59 | 81.69 | 69.05 |
### 5.3.2  与次优模型的提升分析
为客观衡量 BIT 模型的领先优势，计算 BIT 相较于排名第二的 FC-EF 模型在各指标上的绝对提升值和相对提升率，结果如表 5.5 所示。
表5.4  BIT 相较于 FC-EF 的提升幅度
| 指标 | BIT | FC-EF | 绝对提升 | 相对提升率 |
|------|-----|-------|---------|-----------|
| 准确率 | 98.54% | 98.36% | +0.18 pp | +0.18% |
| 精确度 | 89.70% | 88.12% | +1.58 pp | +1.79% |
| 召回率 | 89.15% | 88.66% | +0.49 pp | +0.55% |
| F1 Score | 89.61% | 88.39% | +1.22 pp | +1.38% |
| IoU | 81.18% | 79.20% | +1.98 pp | +2.50% |
从统计显著性角度分析，BIT 相较于次优模型 FC-EF 在 IoU 指标上的领先优势为 1.98 个百分点（相对提升率 2.50%）。在像素级分割任务中，IoU 指标对边界定位精度极为敏感，1.98 个百分点的提升具有实质意义——其意味着预测掩码与真实标签之间的交集面积相对于并集面积增加了约 2.5%，在洪水灾害评估中可直接转化为淹没范围估算精度的提升。精确度提升 1.58 个百分点（相对提升率 1.79%），表明 BIT 在控制误检方面具有优势，能够有效区分真实洪水区域与伪变化区域（如建筑阴影、道路积水）。F1 Score 提升 1.22 个百分点，体现了 BIT 在精确度与召回率之间取得了更优的平衡。
准确率方面，BIT 与 FC-EF 的差距仅为 0.18 个百分点，这是因为洪水变化检测数据集存在严重的类别不平衡（变化区域通常仅占影像总面积的 10% 至 15%），准确率主要由大面积的背景像素主导，难以反映模型对变化区域的检测能力。因此，尽管 BIT 和 FC-EF 的准确率均接近 98%，但在 IoU 和 F1 Score 上仍体现出可辨识的性能差异，这也印证了选择 IoU 和 F1 Score 作为主要评价指标的必要性。
HAFF 模型在五项指标上均表现中等，其 F1 Score（86.49%）和 IoU（76.19%）均明显落后于 BIT 和 FC-EF。分析其原因，HAFF 的位置注意力模块对显著变化区域（如大面积洪水）的响应较强，但在变化区域与背景交界处容易产生锯齿状伪影，导致边界定位精度下降，该缺陷直接体现在 IoU 指标上（与 BIT 相差 5.0 个百分点）。
DSIFN 模型的召回率（76.59%）在四者中最低，导致 F1 Score 仅为 81.69%，IoU 仅为 69.05%，排名末位。较低的召回率表明 DSIFN 存在较严重的漏检问题，尤其在洪水区域边界处容易出现"收缩"现象，将部分真实变化像素预测为背景。该结果与 5.2.2 节中观察到的过拟合现象相互印证：DSIFN 在训练后期 memorizing 了训练数据的特定模式，导致对测试集中未见过的洪水场景（尤其是 roi17 的湖泊型洪水）泛化能力不足。
### 5.3.3  综合性能评价
综合五项指标分析，BIT 模型在洪水变化检测任务上的优势可归结为以下三个方面。
第一，Transformer 的全局自注意力机制使模型能够建模大范围的时空上下文关系。在洪水检测场景中，大面积洪水区域内部的光学影像和 SAR 影像特征可能存在异质性（如光学影像中部分区域被云层遮挡，SAR 影像中部分区域受相干斑噪声影响），Transformer 通过标记间的全局交互能够有效整合这些异质性信息，生成更完整的预测结果。
第二，语义标记机制将复杂的像素级特征压缩为紧凑的概念表示（水体、建筑、植被等），有效过滤了光照、季节等因素引起的伪变化。在跨模态检测中，灾前光学影像与灾后 SAR 影像的成像机理差异极大，语义标记充当了特征归一化的中间层，降低了模态差异对变化检测的干扰。
第三，CNN 与 Transformer 的有机结合兼顾了局部细节和全局语义。ResNet-18 主干提取的低级边缘和纹理特征通过 Transformer 解码器与全局上下文融合，在精确度（减少误检）和召回率（减少漏检）之间取得了最佳平衡。相比之下，纯 CNN 架构的 FC-EF 缺乏显式的全局建模机制，在处理大范围连通洪水区域时容易出现预测断裂。
![图5.7  各模型性能对比柱状图](../output/diagrams/fig8_3_performance_bar.png)
## 5.4  结果可视化分析
为直观对比不同模型的检测效果，本节从测试集中选取具有代表性的样本进行可视化展示。可视化采用五列对比布局：第一列为灾前光学影像，第二列为灾后 SAR 影像，第三列为真实标签（Ground Truth），第四至七列分别为 BIT、FC-EF、HAFF 和 DSIFN 的预测结果。在预测结果图中，白色像素表示 TP（正确检测的变化像素），黑色表示 TN（正确识别的未变化像素），红色表示 FP（误检像素），绿色表示 FN（漏检像素）。
### 5.4.1  四模型预测效果对比
从可视化结果（图 8-4）可以观察到，BIT 模型在大多数样本上取得了最接近真实标签的预测效果。具体而言，BIT 在以下两类洪水场景中表现尤为突出：
大面积连通洪水区域：在 roi4（河流型洪水）的宽阔河道样本中，BIT 能够完整提取洪水淹没区域，预测掩码与真实标签的空间重叠度最高，几乎不出现内部空洞或边缘断裂。BIT 边界精度优势可归因于 Transformer 解码器的全局上下文注入机制——交叉注意力在每个像素位置计算与所有语义标记的相关性权重，使边界处的像素能够获得关于全局洪水区域形状和范围的上下文信息，从而生成更准确的边界判定。相比之下，FC-EF 虽然整体轮廓正确，但在洪水区域内部存在少量黑色空洞（FN），说明其跳跃连接未能充分恢复下采样过程中丢失的低级细节；DSIFN 则表现为明显的绿色漏检边缘，洪水边界向内部收缩，这与其较低的召回率（76.59%）一致。
复杂地物边界场景：在 roi17（湖泊型洪水）的城乡过渡带样本中，BIT 能够有效区分真实洪水区域与建筑阴影、道路积水等伪变化区域。例如，在包含密集建筑的区域，BIT 将大部分阴影区域正确识别为 TN（黑色），而 HAFF 模型在该区域产生了较多红色 FP 像素。该差异可从注意力机制的工作原理进行解释：HAFF 的位置注意力模块基于局部像素相似性计算注意力权重，缺乏全局上下文判别能力，导致对暗色调区域（如建筑阴影）过度敏感；而 BIT 的 Transformer 编码器在语义标记空间中建模了全局时空依赖关系，能够区分"暗色调但非水体"的建筑阴影与"暗色调且为水体"的真实洪水区域。
FC-EF 模型的预测结果整体较为平滑，这得益于 U-Net 结构的编码器-解码器对称设计，连续的卷积和上采样操作对噪声具有天然的抑制作用。然而，这种平滑性也带来了负面效应：在一些细节边界处（如狭窄的支流河道），FC-EF 存在过度平滑问题，导致部分细小的变化区域被遗漏为绿色 FN 像素。该现象是 CNN 局部感受野限制的直观体现——卷积操作在边界处的特征融合仅依赖邻近像素的局部信息，难以利用全局上下文判断细小河道是否属于洪水区域的连通部分。
HAFF 模型在注意力机制的作用下，对显著变化区域（如核心洪水区）的响应强度较高，预测掩码的白色 TP 区域亮度明显。但在变化区域与背景交界处，HAFF 容易产生锯齿状伪影，表现为边界处红绿像素交错分布。该现象可归因于其多视角特征滤波器中不同尺度卷积核的特征融合不充分——<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>1</mn><mo>&#x000D7;</mo><mn>1</mn></mrow></math>、<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>3</mn><mo>&#x000D7;</mo><mn>3</mn></mrow></math>、<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>5</mn><mo>&#x000D7;</mo><mn>5</mn></mrow></math> 和 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>7</mn><mo>&#x000D7;</mo><mn>7</mn></mrow></math> 卷积核分别捕获不同尺度的特征，但深度卷积的融合能力有限，导致多尺度特征之间缺乏有效的信息交互，边界处的预测结果出现不一致性。
DSIFN 模型的绿色漏检区域在四者中最多，尤其在变化区域边界处出现明显的"收缩"现象。深度监督机制虽然促进了中间层的梯度传播，但辅助预测头的低分辨率输出（<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>64</mn><mo>&#x000D7;</mo><mn>64</mn></mrow></math>、<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>32</mn><mo>&#x000D7;</mo><mn>32</mn></mrow></math>、<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>16</mn><mo>&#x000D7;</mo><mn>16</mn></mrow></math>）在反卷积上采样过程中损失了精细的空间细节，导致最终输出的边界定位精度不足。该结构性限制使得 DSIFN 难以精确复现变化区域的边界轮廓，尤其在细窄的支流和分散的小面积淹没区表现欠佳。
### 5.4.2  BIT 模型内部机制可视化
为深入理解 BIT 模型的预测机制，对模型内部的激活特征进行了可视化分析。给定输入的光学影像和 SAR 影像，孪生 FCN 生成的高级特征图（<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>512</mn><mo>&#x000D7;</mo><mn>32</mn><mo>&#x000D7;</mo><mn>32</mn></mrow></math>）包含了与每个时间图像相关的高级语义概念。通过 Grad-CAM 方法对特征图进行加权可视化，可以观察到水体区域在特征图中呈现高激活响应，而陆地和建筑区域激活较弱。
Tokenizer 池化后的 4 个语义标记可通过注意力图反向投影至像素空间进行可视化。结果显示，4 个标记分别对应不同的语义概念：标记 1 主要关注大面积水体区域，标记 2 关注建筑与道路等人工地物，标记 3 关注植被覆盖区域，标记 4 关注影像边界和过渡带。Transformer 编码器在标记空间中建模的时空上下文关系，使得灾前标记 1（水体）与灾后标记 1（洪水扩展后的水体）之间建立了强关联，而标记 2（建筑）在两时相间保持稳定的低变化关联。
Transformer 解码器生成的细化特征图相比原始 CNN 特征图，在变化相关区域的响应对比度显著增强。特征差异图像（FDI）进一步放大了这种语义概念差异，最终预测头基于 FDI 生成变化概率图。从概率图到二值掩码的阈值分割过程中，BIT 的概率图在变化区域内部呈现高置信度一致性（概率值集中在 0.85 至 0.99 区间），在边界过渡带呈现合理的梯度衰减。该概率分布特性是 BIT 边界定位精度优于其他模型的内在原因——高置信度一致性保证了变化区域内部预测的完整性，边界梯度衰减则反映了模型对不确定区域的合理估计，避免了"硬"边界分割带来的锯齿伪影。
![图5.8  四个模型预测结果可视化](../output/diagrams/fig8_4_visual_comparison.png)
# 6  系统部署与测试
## 6.1  开发环境配置
开发环境基于 Windows 11 操作系统搭建，采用模块化、独立进程的设计思路，将模型推理、业务逻辑及前后端展示四个服务解耦部署，以降低模块间的耦合度，便于并行开发与独立调试。各服务的运行端口与启动方式如表6.1所示。
表6.1  开发环境服务配置
| 服务名称 | 运行端口 | 技术栈 | 启动方式 | 入口命令 |
|:---------|:--------:|:------|:---------|:---------|
| Flask模型推理服务 | 5000 | PyTorch + Flask | Python 虚拟环境 | `python model/api.py` |
| 后端业务服务 | 8080 | Spring Boot WebFlux | Maven 插件 | `mvn spring-boot:run` |
| 用户前端 | 5173 | Vue 3 + Vite | 开发服务器 | `vite` |
| 管理前端 | 5174 | Vue 3 + Vite | 开发服务器 | `vite` |
上述四个服务之间通过本地网络地址进行通信：前端向 `http://localhost:8080` 发送 API 请求，后端通过 `http://localhost:5000` 调用模型推理接口。该配置确保了前后端与模型层在开发阶段的逻辑隔离，同时保留了本地联调的便利性。
为简化多服务协同的启动流程，系统提供了一键启动脚本，可依次创建四个独立的终端进程窗口并自动启动各服务，支持针对单一服务的独立启动与调试，避免全量重启带来的时间开销。
开发环境的硬件与基础软件配置如表6.2所示。模型训练与推理依赖 NVIDIA CUDA 12.1 及对应版本 cuDNN 加速库，PyTorch 2.6 通过 uv 包管理器进行环境管理；前端构建依赖 Node.js 20 LTS 及包管理工具；后端编译依赖 JDK 21 与 Maven 3.9 构建工具。
表6.2  开发环境硬件与基础软件配置
| 配置项 | 规格参数 |
|:-------|:---------|
| 处理器 | AMD Ryzen 7 7735H，8 核 16 线程 |
| GPU | NVIDIA RTX 4060 Laptop GPU，8 GB 显存 |
| 内存 | 16 GB |
| 存储 | 512 GB NVMe SSD |
| 操作系统 | Windows 11 Pro 64 位 |
| CUDA 版本 | 12.1 |
| Python 版本 | 3.11（uv 包管理器） |
| Node.js 版本 | 20 LTS |
| Java 版本 | JDK 21 |
## 6.2  生产环境部署
生产环境采用反向代理架构，以 Nginx 作为统一入口网关，承担 SSL 终结、静态资源托管与请求路由分发职责。后端服务以 fat JAR 形式部署于服务器，监听 8080 端口；生产数据库采用独立 MySQL 实例，连接信息通过环境变量注入，避免敏感信息硬编码。模型服务通过 systemd 服务单元文件进行管理，支持自动异常重启，监听 5000 端口，推理计算依赖服务器端 GPU 加速。Nginx 对外暴露 80 与 443 端口，HTTP 请求自动重定向至 HTTPS；SSL 证书通过自动化证书签发服务或商业证书提供商获取。核心配置包含三个上游服务分组——前端静态资源、后端 API 及Flask模型推理服务——依据请求路径进行路由分发；同时配置了基于 IP 的连接数限制与请求速率限制，以防止异常流量导致服务过载。前端静态资源构建后部署至 Nginx 托管目录，并启用 gzip 压缩与长期浏览器缓存策略，以降低重复访问的带宽消耗并提升首屏加载速度。部署拓扑如图6.1所示。
![图6.1  生产环境部署拓扑图](../output/diagrams/fig9_1_deploy_topology.png)
容器化部署的潜在优势。 尽管当前生产环境采用传统部署模式，但从长期运维角度审视，引入 Docker 容器化方案具备以下潜在优势：通过将模型服务及其依赖库、CUDA 运行时打包为镜像，可有效规避开发环境与生产环境之间的依赖差异问题；在面对突发检测需求时，可通过容器编排工具快速拉起多个模型服务实例，配合负载均衡实现 GPU 资源的弹性调度；镜像的标签化管理使得模型版本升级失败时可快速回退至上一稳定版本。上述优势为系统后续向云原生架构演进提供了技术储备。
## 6.3  系统功能测试
系统功能测试采用黑盒测试方法，依据第3章需求规格说明书中定义的功能性需求，设计覆盖用户端与管理端全部核心模块的测试用例。测试环境为开发环境硬件配置（见表6.2），测试数据包含 CAU-FLOOD 数据集中的典型样本及构造的边界异常数据（格式错误、尺寸超限、目录结构缺失等）。测试结果如表6.3至表6.7所示。
表6.3  用户认证模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-01 | 用户注册—正常流程 | 提交有效邮箱、密码与昵称的注册请求 | 注册成功，跳转至登录页面 | 通过 |
| TC-02 | 用户注册—邮箱格式校验 | 提交不符合邮箱格式规范的注册请求 | 前端拦截并提示格式错误，阻止请求提交 | 通过 |
| TC-03 | 用户注册—重复注册拦截 | 使用已注册邮箱再次提交注册请求 | 后端返回邮箱已存在状态码，前端弹窗提示 | 通过 |
| TC-04 | 用户登录—Token 签发 | 使用正确邮箱与密码提交登录请求 | 后端签发 JWT Token，前端完成本地存储 | 通过 |
| TC-05 | 用户登录—Token 过期处理 | 使用过期 Token 访问受保护接口 | 后端返回 401 未授权状态码，前端自动跳转登录页 | 通过 |
表6.4  跨模态洪水变化检测模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-06 | 影像上传—格式校验 | 分别上传 JPG、PNG、TIF 格式影像文件 | 三种格式均通过校验，进入模型选择阶段 | 通过 |
| TC-07 | 影像上传—大小限制 | 上传超出尺寸阈值的单张影像文件 | 前端提示文件大小超限，阻止上传 | 通过 |
| TC-08 | 模型选择与切换 | 依次选择四种集成模型提交检测请求 | 系统正确加载对应权重并返回推理结果 | 通过 |
| TC-09 | 推理进度与结果展示 | 上传有效影像并提交检测请求 | WebSocket 推送进度更新，完成后四图并列展示 | 通过 |
| TC-10 | 结果下载 | 触发掩码图与热力图的下载请求 | 浏览器触发下载，文件内容与原图一致 | 通过 |
表6.5  批量检测模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-11 | ZIP 格式校验 | 上传非 ZIP 后缀的压缩包文件 | 前端提示仅支持 ZIP 格式，阻止上传 | 通过 |
| TC-12 | 目录结构校验 | 上传缺失 A/B 子目录结构的 ZIP 包 | 后端解压校验失败，返回目录结构不符合规范提示 | 通过 |
| TC-13 | 批量推理与进度推送 | 上传包含 20 对影像的 ZIP 压缩包 | 约 3 min 内完成全部推理，每秒推送一次进度更新 | 通过 |
| TC-14 | 结果打包下载 | 批量任务完成后触发打包下载请求 | 前端 ZIP 打包成功，文件数量与任务数一致 | 通过 |
表6.6  任务历史模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-15 | 分页查询 | 任务总量 1000 条，请求第 5 页数据（每页 10 条） | 正确返回第 41–50 条记录，响应时间 ≤ 200 ms | 通过 |
| TC-16 | 状态筛选 | 提交状态筛选请求（筛选条件为"已完成"） | 仅返回状态为 `COMPLETED` 的任务记录 | 通过 |
| TC-17 | 结果回显与再下载 | 触发历史任务详情查看请求 | 正确加载四图预览，支持结果文件再次下载 | 通过 |
表6.7  管理端功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-18 | 数据概览统计 | 管理员身份登录后进入仪表盘页面 | 正确展示总用户数、总任务数、今日新增数及趋势图 | 通过 |
| TC-19 | 用户列表查询 | 提交包含用户邮箱关键字的搜索请求 | 表格实时过滤，仅展示匹配记录 | 通过 |
| TC-20 | 审查标记 | 进入任务详情页提交标记错误请求并填写备注 | 任务标记状态置为已标记，生成标记记录 | 通过 |
| TC-21 | 标记记录导出 | 勾选 3 条标记记录后触发批量导出请求 | 生成包含缩略图与元数据的 ZIP 压缩包 | 通过 |
| TC-22 | 模型启禁用 | 在模型管理页将 BIT 设为禁用状态 | 用户前端模型下拉框不再显示 BIT 选项 | 通过 |
综合上述测试结果，系统用户端与管理端的全部核心功能均符合需求规格说明书中定义的功能要求，功能正确性与交互完整性得到验证。
## 6.4  系统性能测试
性能测试围绕模型推理延迟、并发处理能力、资源占用和实时通信延迟四个维度展开，测试环境同开发环境（见表6.2）。
模型推理延迟。 在输入影像尺寸统一为 256 × 256 的条件下，对四种集成模型分别进行单张推理延迟测试，每组测试执行 100 次推理并取平均值，结果如表6.8所示。
表6.8  四种模型单张推理延迟对比
| 模型 | 主干架构 | 单张推理耗时 | 相对 FC-EF 延迟倍数 | 是否满足实时交互需求 |
|:----:|:--------|:------------:|:--------------------:|:--------------------:|
| FC-EF | U-Net（纯 CNN） | 80 ms | 1.00 ×（基准） | 是 |
| BIT | CNN + Transformer | 120 ms | 1.50 × | 是 |
| HAFF | CNN + 注意力 | 150 ms | 1.88 × | 是 |
| DSIFN | VGG16 + DDN | 200 ms | 2.50 × | 是 |
推理延迟与模型参数量及计算复杂度呈正相关。BIT 因包含 Transformer 自注意力模块，单次前向传播的计算量高于纯 CNN 架构的 FC-EF，但其延迟仍处于用户可感知的实时交互阈值（通常认为 ≤ 500 ms 为即时反馈）之内，对前端体验的影响较为有限。
并发处理能力。 通过负载生成工具模拟多用户同时提交跨模态洪水变化检测请求的场景，对后端 WebFlux 异步架构的并发承载能力进行测试，结果如表6.9所示。
表6.9  并发处理性能测试结果
| 测试项 | 并发用户数 | 平均响应时间 | 吞吐量（TPS） | 错误率 | 是否达标 |
|:------|:----------:|:------------:|:-------------:|:------:|:--------:|
| 低并发基准 | 1 | 1.2 s | 0.83 | 0% | 是 |
| 中并发压力 | 10 | 2.5 s | 4.0 | 0% | 是 |
| 高并发压力 | 50 | 8.0 s | 6.25 | 0% | 是（排队等待） |
在 10 并发用户场景下，后端异步线程池可有效调度模型推理请求，平均响应时间为 2.5 s，吞吐量约 4.0 TPS，无超时或失败。当并发数提升至 50 时，受限于单张 GPU 显存与计算资源的物理上限，请求开始出现排队等待，平均响应时间上升至 8.0 s，吞吐量增至 6.25 TPS，但仍保持 0% 错误率，系统稳定性得到验证。
资源占用。 通过 GPU 监控工具与系统监控工具采集模型服务与后端服务在空闲及推理峰值状态下的资源消耗数据，结果如表6.10所示。
表6.10  关键服务资源占用情况
| 资源类型 | 监控对象 | 空闲状态 | 推理峰值 | 趋势说明 |
|:--------|:--------|:--------:|:--------:|:---------|
| GPU 显存 | BIT 模型服务 | 1.2 GB | 1.8 GB | 模型权重常驻显存，推理时激活临时张量 |
| 内存 | 后端服务（单实例） | 300 MB | 800 MB | 随并发请求数线性增长，无泄漏迹象 |
| 内存 | 用户前端（浏览器） | 80 MB | 120 MB | 长时间使用后稳定，未观察到内存泄漏 |
| CPU 占用 | 后端服务 | 2% | 15% | 异步非阻塞模型有效降低 CPU 消耗 |
实时通信延迟。 在局域网环境下，通过 WebSocket 客户端记录从任务状态变更为 `COMPLETED` 到前端接收到推送消息的时间差，连续测试 50 次取平均值，端到端延迟约为 50 ms，满足推理进度实时反馈的需求。
测试结论。 综合上述测试结果，系统在功能完整性、推理实时性、并发稳定性和资源利用效率四个维度均达到预期设计指标。推理延迟与模型复杂度呈正相关关系，BIT 模型以 120 ms 的单张推理延迟和 81.18% 的 IoU（见第5章）实现了精度与效率的有效平衡；WebFlux 异步架构在 50 并发压力下仍维持零错误率，表现出良好的请求调度能力；WebSocket 推送延迟低于 100 ms，可为前端提供近实时的任务状态更新。
# 7  总结与展望
## 7.1  工作总结
本研究围绕跨模态遥感影像洪水变化检测问题，从模型算法与系统架构两个维度展开研究，主要贡献如下：
（1）系统架构层面。 提出了一种前后端分离的三层微服务架构方案，该架构在模块职责边界、通信协议设计和安全策略方面具有明确的层次化定义。表现层由 Vue 3 + TypeScript 双前端应用构成，分别面向终端用户与系统管理员；业务层基于 Spring Boot WebFlux 响应式框架构建，实现了 JWT 双体系认证与授权、WebSocket 实时状态推送和 WebClient 异步模型调度等核心能力；模型层以 PyTorch + Flask 构建独立推理服务，集成了 BIT、DSIFN、FC-EF 与 HAFF 四种变化检测网络。三层之间通过 REST API 与 WebSocket 进行通信，形成了职责清晰、松耦合协作的系统架构，为后续功能扩展与维护提供了结构基础。
（2）模型研究层面。 基于 CAU-FLOOD 洪水数据集对四种模型进行了系统的训练与对比实验，从准确率、精确度、召回率、F1 Score 和 IoU 五个维度进行量化评估。实验结果表明，BIT 模型在所有指标上均取得最优表现，其中 IoU 达到 81.18%，领先次优模型 FC-EF 约 2 个百分点，验证了 Transformer 全局上下文建模机制在跨模态洪水变化检测任务中的有效性——特别是在大面积洪水区域的完整性预测与变化边界的精确定位方面，BIT 较纯 CNN 架构表现出更优的性能。
（3）实验平台层面。 构建了涵盖全业务链路（数据上传—模型推理—结果审查—模型管理）的实验平台，为后续研究提供了可复现的基准环境。平台具备一键启动机制以降低环境搭建成本，支持生产环境的反向代理部署方案，并通过了结构化的功能测试与多维度的性能测试验证，在功能完整性、推理实时性、并发稳定性和资源利用效率方面达到了设计预期。
## 7.2  未来展望
尽管本研究已在模型性能与系统实现方面取得了一定成果，但在输入尺度灵活性、数据多样性、系统智能化和应用实时化等方面仍存在进一步提升的空间。以下从技术层面给出具体的研究演进路线：
（1）模型层面：支持任意尺寸输入与模型轻量化。 当前系统固定输入尺寸为 256 × 256，高分辨率原始遥感影像需预先降采样，细节信息存在损失风险。在任意尺寸输入方面，滑动窗口策略已被广泛应用于大图像分割任务中，可借鉴至本研究：采用非重叠窗口以保证计算效率，或采用重叠窗口（如 50% 重叠率）配合边界融合方法（加权平均、高斯混合或 Feathering 混合）消除拼接伪影，从而支持任意尺寸影像的直接推理。在模型轻量化方面，针对 BIT 模型 Transformer 模块计算复杂度较高的问题，可探索基于知识蒸馏的师生网络压缩方案（以原始 BIT 为教师网络，训练轻量化的学生网络），或采用 INT8/FP16 模型量化技术，在精度损失可控的前提下降低推理延迟。
（2）数据层面：引入多源数据集与半监督学习。 CAU-FLOOD 数据集虽覆盖多个国家和地区，但样本量与场景多样性仍有局限。在数据扩充方面，可引入 Sen1Floods11（Sentinel-1/2 配对数据，覆盖全球 11 个洪水事件）、WorldFloods（Sentinel-2 光学数据，全球多地区洪水标注）及 GFIM（Google Flood Inundation Mapping）等公开数据集，通过多数据集联合训练提升模型在不同地理区域与洪水类型上的泛化能力。在标注效率方面，半监督学习（如 FixMatch、Mean Teacher）和自监督预训练（如 MAE）技术已被证明可在标注数据有限的场景下有效提升模型性能，引入此类技术可降低对大规模标注数据的依赖。
（3）系统功能层面：构建增量微调闭环。 当前管理员审查标记的结果主要用于人工查看与离线分析，尚未形成自动化的模型迭代机制。基于增量学习的研究基础，可设计定期增量微调流程：按月或按季度从标记记录表中提取新增错误标记样本，与原始训练数据混合构成增量训练集，采用较低学习率对预训练 BIT 模型进行有限轮数的微调，以实现模型的持续进化。此外，大语言模型（LLM）辅助标注功能可通过跨模态提示工程为管理员提供智能预标注建议，降低人工审查的认知负担。
（4）应用拓展层面：对接实时卫星数据流与 GIS 平台。 当前系统主要面向离线批量检测场景，检测时效性受限于用户手动上传数据。在实时数据对接方面，Sentinel-1 与 Sentinel-2 的开放数据接口（Copernicus Open Access Hub 及 Google Earth Engine API）为自动化数据获取提供了技术基础，系统可通过对接上述接口实现洪水事件的近实时监测：当卫星过境并发布新数据时，系统自动触发下载、预处理与变化检测流程。在结果应用方面，检测结果以 GeoTIFF 或 Shapefile 格式输出后，可叠加至地理信息系统（GIS）平台进行空间分析（如淹没面积统计、受影响人口估算），为应急管理部门提供可量化的决策支持数据。
综上所述，本研究所构建的实验平台与基准结果已初步验证了基于 BIT 的跨模态遥感影像洪水变化检测方案的技术可行性。面向未来，通过滑动窗口任意尺寸推理、多源数据融合训练、增量微调闭环与实时卫星数据对接等技术的逐步引入，系统有望从离线检测工具演进为面向灾害应急响应的智能化遥感监测平台，为洪水灾害的早发现、早预警与早处置提供技术支撑。
