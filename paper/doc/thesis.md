# 1  绪论
## 1.1  研究背景与意义
洪水灾害是全球范围内发生频率最高、危害最严重的自然灾害之一，因其影响范围广、突发性强，对人民生命财产安全和国民经济建设构成严重威胁。洪水监测的关键在于准确识别洪水淹没范围，即洪水水体的空间分布提取。传统洪水信息获取方式主要依赖实地调查与人工测绘，存在耗时长、覆盖范围有限、时效性不足等缺陷，难以满足大范围快速响应的需求。遥感技术以其覆盖范围广、重访周期短、不受地面通行条件限制等优势，为大尺度洪水监测提供了有效的数据支撑。
洪水变化检测利用灾前与灾后遥感影像进行对比分析，以识别洪水淹没区域的空间范围。在实际应用中，洪水事件通常伴随持续阴雨天气与大面积云层覆盖，光学遥感影像此时难以获取清晰的地表信息。合成孔径雷达(SAR)工作于微波波段，具备穿透云层的能力，能够在恶劣天气条件下持续提供观测数据。在SAR影像中，水体表面近似镜面反射，仅有少量信号返回雷达接收系统，呈现低后向散射特征；陆地表面则产生漫反射，后向散射信号较强。因此水体在SAR影像中呈暗色调，与陆地形成明显对比，为洪水信息提取提供了基础。
基于光学影像的洪水检测起步较早，技术相对成熟。光学影像具有丰富的光谱信息和较高的空间分辨率，在晴空条件下能够清晰反映地物的空间分布。但光学波段较短，易受云、雨、霾等天气影响，而洪水事件发生时云层覆盖频繁，严重制约了光学遥感的实际效能。SAR影像虽具备全天候优势，但同样存在固有局限：山体阴影等暗目标在影像上与水体特征相似，容易导致误检；此外相干斑噪声和地形引起的几何畸变也增加了影像解译的难度。
综上，光学影像与SAR影像各有优劣，单一模态难以完全满足洪水变化检测的需求。将灾前光学影像的空间细节与灾后SAR影像的全天候观测能力结合，形成互补的跨模态检测方案，是当前洪水遥感监测的重要方向。基于此，本文搭建了一个跨模态洪水变化检测系统，在CAU-FLOOD数据集上对比了BIT、FC-EF、DSIFN和HAFF四种变化检测网络的效果。实验表明BIT模型综合表现最优，因此将其作为系统的主要推理引擎。
## 1.2  国内外研究现状
### 1.2.1  传统变化检测方法
变化检测作为遥感图像分析的核心技术，旨在通过对同一地理区域不同时相获取的遥感影像进行比较分析，识别并提取地表发生变化的位置与范围。随着遥感数据源日益丰富和深度学习技术的快速发展，变化检测方法经历了从传统图像处理到深度神经网络的技术演进，并逐步向跨模态融合与系统平台化方向发展。
早期的变化检测方法主要基于像素级或对象级的图像代数运算、分类后比较以及阈值分割等技术。图像代数运算方法如图像差值法、比值法和变化向量分析等，通过直接比较两时相影像的像素值差异来检测变化区域；分类后比较法则先对各时相影像进行独立分类，再通过分类结果的空间叠加来识别变化。这类方法计算简单、易于实现，在特定场景下可取得一定效果，但普遍存在对噪声敏感、特征表达能力有限、难以处理复杂地表覆盖变化等固有缺陷。当面对异质传感器数据时，传统方法因光谱特征空间不一致而性能急剧下降，难以满足高精度变化检测的需求。
### 1.2.2  基于卷积神经网络
近年来，深度学习技术的突破性进展为遥感影像变化检测带来了新的发展。全卷积网络凭借编码器-解码器结构与端到端的学习能力，在变化检测任务中得到广泛应用。根据双时相特征融合方式的不同，这些方法可分为早期融合、孪生网络与双流架构三类。早期融合以FC-EF(Fully Convolutional Early Fusion)为代表，将双时相影像在通道维度直接拼接后输入单分支U-Net，结构简洁但未显式对比双时相之间的特征差异；孪生网络以FC-Siam-conc为代表，采用共享权重的孪生编码器分别提取双时相特征，通过跳跃连接融合多尺度信息，在保持特征可比性的同时提升了检测精度；双流架构以DSIFN(Deeply Supervised Image Fusion Network)为代表，以两个独立的编码器分支分别提取双时相深度特征，并在编码器各层级引入辅助监督信号，通过深度监督的差异判别网络融合多级特征，增强边界定位能力。此外，HAFF(Hierarchical Attention Feature Fusion)引入注意力机制，通过多尺度卷积融合滤波器集成了位置注意力模块和多视角特征滤波器块，以不同尺度的卷积核从多视角提取特征，增强变化区域的可区分性。上述CNN方法在局部特征提取方面表现良好，但局部感受野的限制制约了对大范围空间上下文关系的建模能力。
### 1.2.3  基于Transformer
随着Transformer架构在自然语言处理领域取得成功，研究者将其引入计算机视觉任务。Vision Transformer(ViT)将图像切分为固定大小的图像块并展开为序列，通过自注意力机制建模图像块之间的全局依赖关系，克服了CNN感受野受限的缺陷。然而，ViT直接将每个图像块视为一个标记，序列长度与图像分辨率呈二次方关系，直接应用于高分辨率遥感影像时计算开销较大。
BIT(Bitemporal Image Transformer)针对变化检测任务对Transformer进行了适配。该模型采用CNN+Transformer的混合架构：首先通过孪生全卷积网络分别提取双时相影像的局部语义特征，然后由Tokenizer模块将密集的像素级特征压缩为少量语义标记，在紧凑的标记空间中利用Transformer编码器建模双时相之间的全局时空上下文，最后通过解码器将上下文信息注入像素空间，由变化预测头输出变化概率图。语义标记压缩机制将自注意力的计算复杂度从与像素数平方成正比降低至与标记数平方成正比，使BIT能够在较低计算开销下处理遥感影像的全局变化检测。
### 1.2.4  跨模态变化检测方法
跨模态变化检测利用不同传感器获取的双时相影像进行分析，典型场景如灾前光学影像与灾后 SAR 影像的对比。光学影像记录地物的光谱反射特性，空间分辨率高、光谱信息丰富；SAR 影像记录地物的后向散射特性，具备全天候、全天时工作能力。将两者结合可以实现优势互补，尤其适用于洪水等伴随恶劣天气的灾害监测场景。
异质传感器数据的成像机理不同，像素值无法直接比较，跨模态变化检测的核心困难在于如何将不同模态的影像映射至共享特征空间进行比较。深度学习方法通过端到端的特征提取，在特征空间而非像素空间进行差异判别，为解决这一问题提供了可行的技术路线。根据跨模态特征对齐与融合策略的不同，现有方法可分为三类：早期融合方法直接拼接不同模态影像的原始像素后输入单分支网络，依靠编码器在前几层隐式地融合两模态特征，以 FC-EF 为代表，结构简洁但未显式对齐模态间特征分布，适用于对计算效率要求较高的基线场景；双流方法为各模态配备独立的编码器分支，分别提取特征后再进行差异判别，以 DSIFN 为代表，其深度监督机制与注意力模块有助于缓解模态差异带来的特征偏移，在边界定位方面具有优势；注意力融合方法则通过可学习的注意力权重动态调节多模态特征的贡献，以 HAFF 为代表，其位置注意力与多视角特征滤波机制对异构数据的分布差异具有较好的适应性。此外，BIT 采用 CNN 与 Transformer 的混合架构，先在像素级提取局部特征，再通过语义标记将特征压缩至紧凑的标记空间，借助 Transformer 自注意力机制在统一空间中建模双时相之间的全局依赖关系，间接实现了跨模态特征的对齐与融合，在变化区域的完整性和边界精度方面均有较好表现。
## 1.3  论文主要工作
本文的主要工作是搭建了一个跨模态洪水变化检测平台，便于非专业用户通过Web界面完成洪水变化检测，并在平台上对比了四种变化检测网络的效果。具体包括以下三个方面：
(1)模型选型与评估
选取四种变化检测网络在跨模态洪水数据集上进行对比训练与评估，BIT综合表现最优，选为系统主要推理引擎。
(2)系统架构设计
采用前后端分离的四层架构，表现层分用户端与管理端独立部署，业务层基于响应式框架构建，模型服务层与业务层解耦，层间通过REST API与WebSocket通信。
(3)平台实现
围绕用户端与管理端两类功能性需求设计数据库，支撑单次检测、批量检测与审查标记三个核心业务流程，经测试验证系统在功能完整性、推理性能与安全性方面均达到设计要求。
## 1.4  论文组织结构
全文共七章，各章内容安排如下：
第1章为绪论，介绍洪水变化检测的研究背景，梳理国内外变化检测方法的研究现状，并概括本文的主要工作。
第2章为相关技术基础，介绍变化检测的数学原理、BIT模型的结构原理以及FC-EF、DSIFN、HAFF三种对比模型的核心思路，并分析前后端开发技术栈的选型依据。
第3章为模型训练与性能分析，介绍CAU-FLOOD数据集与预处理、损失函数、评价指标及训练配置，对比四个模型的训练过程与测试结果，并进行可视化分析与综合性能评价。
第4章为系统需求与架构设计，分别从用户端和管理端梳理功能性需求，定义非功能性需求，并给出分层架构的总体设计方案。
第5章为系统详细设计与实现，描述跨模态洪水变化检测、批量检测、审查标记三个核心业务流程，以及用户端、管理端、后端和模型服务的具体实现与数据库设计。
第6章为系统部署与验证，介绍开发环境与Docker容器化部署方案，给出功能测试和非功能性测试的结果与结论。
第7章为总结与展望，总结本文的工作成果与不足，并对后续改进方向进行讨论。
# 2  相关技术基础
## 2.1  遥感影像变化检测
给定同一地理区域不同时相的两幅已配准(像素坐标与地理坐标对齐)遥感影像，设其分别为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>1</mn></msub></mrow></math> 和 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>2</mn></msub></mrow></math>，地理区域为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003A9;</mi><mo>&#x02282;</mo><msup><mi>&#x0211D;</mi><mn>2</mn></msup></mrow></math>，目标是学习一个二元标记函数将每个像素分类为变化或未变化：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>y</mi><mi>:</mi><mi>&#x003A9;</mi><mo>&#x02192;</mo><mo stretchy="false">&#x0007B;</mo><mn>0</mn><mo>&#x0002C;</mo><mn>1</mn><mo stretchy="false">&#x0007D;</mo></mrow></math>
<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>y</mi><mo stretchy="false">&#x00028;</mo><mi>i</mi><mo>&#x0002C;</mo><mi>j</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mn>1</mn></mrow></math> 表示该位置发生变化，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>y</mi><mo stretchy="false">&#x00028;</mo><mi>i</mi><mo>&#x0002C;</mo><mi>j</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mn>0</mn></mrow></math> 表示未变化。给定模型参数 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x00398;</mi></mrow></math>，变化检测通过最大化条件概率来估计最优标记：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mover accent="true"><mrow><mi>y</mi></mrow><mo>&#x0005E;</mo></mover><mo>&#x0003D;</mo><mi>arg</mi><msub><mo>max</mo><mrow><mi>y</mi></mrow></msub><mi>P</mi><mo stretchy="false">&#x00028;</mo><mi>y</mi><mo>&#x02223;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo></mrow></math>
在有监督学习中，利用标注数据集 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x1D49F;</mi></mrow></math> 通过最小化损失函数优化模型参数：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><msup><mi>&#x00398;</mi><mo>&#x0002A;</mo></msup><mo>&#x0003D;</mo><mi>arg</mi><msub><mo>min</mo><mrow><mi>&#x00398;</mi></mrow></msub><munder><mo>&#x02211;</mo><mrow><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mo>&#x0002C;</mo><mi>y</mi><mo stretchy="false">&#x00029;</mo><mo>&#x02208;</mo><mi>&#x1D49F;</mi></mrow></munder><mi>L</mi><mo stretchy="false">&#x00028;</mo><mi>f</mi><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0002C;</mo><mi>y</mi><mo stretchy="false">&#x00029;</mo></mrow></math>
其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>f</mi><mo stretchy="false">&#x00028;</mo><mo>&#x000B7;</mo><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo></mrow></math> 为参数化的变化检测模型，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>L</mi></mrow></math> 为损失函数。在本文的跨模态场景中，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>1</mn></msub></mrow></math> 为灾前光学影像，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>2</mn></msub></mrow></math> 为灾后 SAR 影像，二者成像机理与数据分布存在本质差异，像素值不可直接比较。模型需分别对两种模态提取特征，映射至共享特征空间后进行比较判别：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>f</mi><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>g</mi><mo stretchy="false">&#x00028;</mo><msub><mi>&#x003C6;</mi><mn>1</mn></msub><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo stretchy="false">&#x00029;</mo><mo>&#x0002C;</mo><msub><mi>&#x003C6;</mi><mn>2</mn></msub><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>2</mn></msub><mo stretchy="false">&#x00029;</mo><mo stretchy="false">&#x00029;</mo></mrow></math>
其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>&#x003C6;</mi><mn>1</mn></msub></mrow></math>、<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>&#x003C6;</mi><mn>2</mn></msub></mrow></math> 分别为光学和 SAR 影像的特征提取器，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>g</mi></mrow></math> 为差异判别函数，输出变化概率图。洪水变化检测即在此框架下，将像素分类为洪水区域与非洪水区域。
模型性能采用准确率(Accuracy)、精确度(Precision)、召回率(Recall)、F1 Score 和交并比(IoU)五项指标进行量化评价，各指标的公式定义与详细分析见第 3.1.4 节。
## 2.2  BIT模型原理
BIT(Bitemporal Image Transformer)是一种面向高分辨率遥感图像变化检测的深度学习模型，其核心思想是将感兴趣的变化高级概念通过少数几个紧凑的视觉词，即语义标记(semantic tokens)来表示。该模型充分利用了Transformer架构在全局上下文建模方面的能力，通过将CNN提取的局部语义特征压缩到标记空间中进行时空关系推理，有效提升了变化检测的精度与完整性。
BIT模型的整体架构由四个核心组件构成：基于孪生全卷积网络(Siamese FCN)的语义特征提取器、Tokenizer模块、Transformer编码器-解码器模块以及变化预测头，其结构如图2.1所示。各组件的职责与数据流如下所述。
![图2.1  BIT模型结构图](../pictures/12.png)
(1)孪生全卷积特征提取器
输入层接收配对的灾前光学影像与灾后SAR影像，两张图像分别通过一个共享权重的孪生全卷积网络提取高级语义特征。FCN主干网络通常采用ResNet或类似的卷积骨干，通过多层卷积与下采样操作输出特征图。设输入影像尺寸为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>H</mi><mo>&#x000D7;</mo><mi>W</mi></mrow></math>，则输出特征图的空间分辨率降低为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>h</mi><mo>&#x000D7;</mo><mi>w</mi></mrow></math>(通常为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>H</mi><mo>&#x0002F;</mo><mn>16</mn><mo>&#x000D7;</mo><mi>W</mi><mo>&#x0002F;</mo><mn>16</mn></mrow></math>)，通道维度升高至 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>C</mi></mrow></math>，从而在保持丰富语义信息的同时降低后续Transformer模块的计算开销。
(2)Tokenizer模块
Tokenizer模块是BIT的核心创新之一，负责将CNN输出的密集像素级特征图转换为紧凑的语义标记向量序列。该模块采用可学习的空间注意力池化机制：首先，通过一组 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>1</mn><mo>&#x000D7;</mo><mn>1</mn></mrow></math> 卷积层为特征图的每个空间位置计算注意力权重图；然后，利用这些注意力权重对空间维度进行加权求和，将每个通道的空间信息压缩为固定数量 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>K</mi></mrow></math>(通常远小于 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>h</mi><mo>&#x000D7;</mo><mi>w</mi></mrow></math>)的标记向量。每个标记向量可视为图像中某一关键语义概念的紧凑表示，如水体、建筑、植被等。
从计算效率角度分析，标准Transformer的自注意力机制计算复杂度为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>O</mi><mo stretchy="false">&#x00028;</mo><msup><mi>N</mi><mn>2</mn></msup><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo></mrow></math>，其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>N</mi></mrow></math> 为输入序列长度，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>D</mi></mrow></math> 为特征维度。若直接将CNN特征图的每个空间位置视为一个标记，则 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>N</mi><mo>&#x0003D;</mo><mi>h</mi><mo>&#x000D7;</mo><mi>w</mi><mo>&#x0003D;</mo><mo stretchy="false">&#x00028;</mo><mi>H</mi><mo>&#x0002F;</mo><mn>16</mn><mo stretchy="false">&#x00029;</mo><mo>&#x000D7;</mo><mo stretchy="false">&#x00028;</mo><mi>W</mi><mo>&#x0002F;</mo><mn>16</mn><mo stretchy="false">&#x00029;</mo></mrow></math>，对于 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>256</mn><mo>&#x000D7;</mo><mn>256</mn></mrow></math> 的输入影像，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>N</mi><mo>&#x0003D;</mo><mn>16</mn><mo>&#x000D7;</mo><mn>16</mn><mo>&#x0003D;</mo><mn>256</mn></mrow></math>，对应的自注意力计算量约为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>O</mi><mo stretchy="false">&#x00028;</mo><msup><mn>256</mn><mn>2</mn></msup><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>O</mi><mo stretchy="false">&#x00028;</mo><mn>65536</mn><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo></mrow></math>。Tokenizer模块通过将序列长度从256压缩至 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>K</mi></mrow></math>(通常取4)，使自注意力计算量降低为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>O</mi><mo stretchy="false">&#x00028;</mo><msup><mi>K</mi><mn>2</mn></msup><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>O</mi><mo stretchy="false">&#x00028;</mo><mn>16</mn><mo>&#x000B7;</mo><mi>D</mi><mo stretchy="false">&#x00029;</mo></mrow></math>，计算复杂度缩减至原来的约 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>1</mn><mo>&#x0002F;</mo><mn>4096</mn></mrow></math>。这种语义标记压缩机制使BIT在保持全局建模能力的同时，具备了处理高分辨率遥感影像的计算可行性。
语义标记压缩率可量化为：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>&#x003C1;</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>h</mi><mo>&#x000D7;</mo><mi>w</mi></mrow><mrow><mi>K</mi></mrow></mfrac></mrow></math>
其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003C1;</mi></mrow></math> 为空间位置数与标记数之比。以典型配置为例，当 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>h</mi><mo>&#x0003D;</mo><mi>w</mi><mo>&#x0003D;</mo><mn>32</mn></mrow></math>，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>K</mi><mo>&#x0003D;</mo><mn>4</mn></mrow></math> 时，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003C1;</mi><mo>&#x0003D;</mo><mn>1024</mn><mo>&#x0002F;</mo><mn>4</mn><mo>&#x0003D;</mo><mn>256</mn></mrow></math>，即每1个语义标记平均承载原始特征图中256个空间位置的信息。这种高压缩率确保了Transformer模块可在极低的计算开销下完成全局时空上下文建模。
(3)Transformer编码器-解码器模块
Transformer编码器接收来自两个时间相位的语义标记序列，在紧凑的标记空间中建模它们之间的时空上下文关系。编码器由多层自注意力机制(Self-Attention)和前馈神经网络(Feed-Forward Network, FFN)组成。
自注意力机制的计算过程可形式化描述为：对于输入序列 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>Z</mi><mo>&#x02208;</mo><msup><mi>&#x0211D;</mi><mrow><mi>N</mi><mo>&#x000D7;</mo><mi>D</mi></mrow></msup></mrow></math>，首先通过线性变换得到查询矩阵 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>Q</mi></mrow></math>、键矩阵 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>K</mi></mrow></math> 和值矩阵 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>V</mi></mrow></math>：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>Q</mi><mo>&#x0003D;</mo><mi>Z</mi><msub><mi>W</mi><mi>Q</mi></msub><mo>&#x0002C;</mo><mspace width="1em" /><mi>K</mi><mo>&#x0003D;</mo><mi>Z</mi><msub><mi>W</mi><mi>K</mi></msub><mo>&#x0002C;</mo><mspace width="1em" /><mi>V</mi><mo>&#x0003D;</mo><mi>Z</mi><msub><mi>W</mi><mi>V</mi></msub></mrow></math>
然后计算缩放点积注意力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mtext>Attention</mtext><mo stretchy="false">&#x00028;</mo><mi>Q</mi><mo>&#x0002C;</mo><mi>K</mi><mo>&#x0002C;</mo><mi>V</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mtext>softmax</mtext><mrow><mo stretchy="true" fence="true" form="prefix">&#x00028;</mo><mfrac><mrow><mi>Q</mi><msup><mi>K</mi><mi>T</mi></msup></mrow><mrow><msqrt><mrow><msub><mi>D</mi><mi>k</mi></msub></mrow></msqrt></mrow></mfrac><mo stretchy="true" fence="true" form="postfix">&#x00029;</mo></mrow><mi>V</mi></mrow></math>
其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>D</mi><mi>k</mi></msub></mrow></math> 为键向量的维度，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msqrt><mrow><msub><mi>D</mi><mi>k</mi></msub></mrow></msqrt></mrow></math> 为缩放因子，用于防止点积值过大导致softmax梯度消失。自注意力的计算复杂度为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>O</mi><mo stretchy="false">&#x00028;</mo><msup><mi>N</mi><mn>2</mn></msup><mo>&#x000B7;</mo><msub><mi>D</mi><mi>k</mi></msub><mo stretchy="false">&#x00029;</mo></mrow></math>，其中 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>N</mi></mrow></math> 为序列长度。该二次复杂度是Transformer架构的主要计算瓶颈，也是BIT设计Tokenizer模块进行序列压缩的根本动机。
通过自注意力机制，每个标记都可以关注到同一时相及另一时相的所有其他标记，从而捕获全局的时空依赖关系。这种全局建模能力使BIT能够区分真正的语义变化与由光照、季节、传感器差异等因素引起的伪变化，在跨模态场景下尤为关键。
Transformer解码器将编码器输出的富含上下文信息的标记重新投影回像素空间。解码器通过交叉注意力机制(Cross-Attention)，以原始CNN特征作为查询(Query)，以编码器输出的上下文标记作为键(Key)和值(Value)，将标记中蕴含的全局上下文信息注入到像素级特征中，生成细化的特征图。经过解码器增强后的特征图在变化相关区域具有更强的判别能力，有效抑制了背景区域的干扰响应。
(4)变化预测头
变化预测头首先计算两时相细化特征图之间的特征差异图像(Feature Difference Image, FDI)，即逐像素地计算双时相特征的差的绝对值。FDI经过一个浅层的卷积神经网络进行特征映射与通道压缩，输出单通道的变化概率图。概率图中每个像素的值表示该位置发生变化的置信度，取值范围为 <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo stretchy="false">[</mo><mn>0</mn><mo>&#x0002C;</mo><mn>1</mn><mo stretchy="false">]</mo></mrow></math>，通过设定阈值(通常为0.5)可得到二值化的变化检测结果。
## 2.3  其他变化检测网络
除BIT外，本系统还集成了FC-EF、DSIFN和HAFF三种具有代表性的变化检测网络作为对比模型。三者分别基于不同的技术路线设计，在特征融合方式、监督策略和注意力机制等方面各具特色，以下分别阐述其核心原理、技术差异及适用性分析。
(1)FC-EF
FC-EF(Fully Convolutional Early Fusion)是一种基于U-Net架构的全卷积神经网络，专为变化检测任务设计。该模型采用早期融合策略，将双时相影像在通道维度拼接后输入单分支编码器-解码器网络。编码器包含四个下采样块，通过卷积层、批归一化与ReLU激活提取多尺度特征；解码器通过转置卷积恢复空间分辨率，并引入跳跃连接融合编码器对应层的特征。FC-EF的核心特点在于结构简洁、参数量较小，适合作为轻量级基线模型，但其早期融合策略未能充分利用双时相特征的对比差异，且缺乏全局上下文建模能力。在适用性上，FC-EF适用于计算资源受限或对推理速度要求较高的场景，在洪水检测任务中可作为基线模型用于评估其他复杂方法的性能增益，但对于大面积、不规则边界的洪水区域，其检测完整性可能受限。
(2)DSIFN
DSIFN(Deeply Supervised Image Fusion Network)采用全卷积双流架构与深度监督机制，并以VGG16作为特征提取主干网络。该模型首先通过两个独立的编码器分支分别提取双时相影像的深度特征，然后将提取的多级特征送入深度监督的差异判别网络(DDN)进行变化检测。DSIFN利用通道注意力模块和空间注意力模块融合原始图像的多级深度特征与图像差异特征，并通过在网络中间层直接引入变化图损失进行深度监督，以端到端方式训练。其核心优势在于深度监督机制在中间层引入辅助监督信号，促进了梯度传播并增强了边界定位能力；双流架构分别处理双时相影像，保留了更多的时相特异性信息。在适用性上，DSIFN适用于对边界定位精度要求较高的变化检测场景，对于边界清晰的洪水区域(如河流溢洪)具有较好的检测效果，但其依赖多层级特征融合的复杂结构在跨模态数据上面临特征空间对齐的挑战。
(3)HAFF
HAFF(Hierarchical Attention Feature Fusion)引入了注意力机制，是一种面向同质与异质遥感图像变化检测的方法，其核心组件为多尺度卷积融合滤波器(MCFFs)。MCFFs集成了位置注意力模块(Position Attention Module, PAM)和多视角特征滤波器块(Multi-view Feature Filter Block, MFFB)：PAM通过并行的卷积层和矩阵乘法运算计算空间位置注意力图，增强感兴趣目标的特征表达；MFFB通过不同池化方法和卷积核大小从多视角提取特征，并通过深度卷积(depthwise convolution)进行融合，提高变化区域的可区分性。在适用性上，HAFF的多尺度注意力融合机制对异构数据具有较好的适应性，其多视角特征提取策略能够捕获不同尺度的变化模式，在处理光学-SAR异质数据时展现出一定的特征融合优势，但注意力计算的复杂度相对较高，推理速度可能受到一定影响。
## 2.4  系统开发相关技术
### 2.4.1  后端
(1)Spring Boot WebFlux
Spring Boot WebFlux是Spring生态中的响应式Web框架，基于Reactor库(基于Reactive Streams规范的JVM异步编程库)实现异步非阻塞I/O模型。与传统的Servlet阻塞式模型不同，WebFlux利用少量线程即可支撑大量并发连接，适用于存在长耗时I/O操作或外部服务调用的场景。通过Mono/Flux响应式类型可在不阻塞线程的前提下编排异步任务流，适合需要频繁与外部服务(如数据库、推理服务)交互的业务层场景。
(2)Spring Data JPA
Spring Data JPA是Spring生态中的数据持久化方案，通过Repository接口抽象数据库操作，降低了数据访问层的开发复杂度。底层基于JDBC完成MySQL数据库的连接管理，支持声明式查询方法、分页与排序等通用功能。
(3)JWT
JWT(JSON Web Token)是一种无状态的Token认证协议。服务端签发包含用户标识与权限声明的签名Token，客户端在后续请求中携带该Token完成身份验证，无需在服务端维护会话状态。JWT Token采用对称密钥签名(HMAC-SHA256)保证数据完整性，载荷中可携带用户标识、角色等声明信息。用户密码应通过BCrypt等自适应哈希算法加密存储，防止敏感信息以明文形式泄露。
(4)Flask
Flask是Python生态中的轻量级Web框架，核心依赖少、启动迅速，适合作为深度学习模型的推理服务包装层。配合WebClient(Spring WebFlux的异步HTTP客户端)，可在不阻塞业务线程的前提下完成对推理服务的远程调用。
(5)WebSocket
WebSocket是一种全双工通信协议，支持服务端主动向客户端推送消息，适用于任务进度通知、实时数据更新等场景。与轮询方式相比，WebSocket避免了频繁的HTTP请求开销，降低了网络负载与服务端压力。
(6)SpringDoc OpenAPI
SpringDoc OpenAPI是基于Swagger注解的API文档自动生成工具，遵循OpenAPI 3.0规范。它在编译期根据控制器上的注解生成接口文档，避免了手动维护文档与代码不一致的问题。
### 2.4.2  前端
(1)Vue 3 / TypeScript / Vite
Vue 3是一套用于构建用户界面的渐进式JavaScript框架，其Composition API以组合式函数(Composables)组织组件逻辑，便于将状态管理与副作用封装为可复用单元。TypeScript是JavaScript的超集，提供静态类型检查，在编译阶段捕获类型错误。Vite是基于浏览器原生ES模块的构建工具，开发阶段冷启动与热更新速度快于传统Webpack方案，适合现代前端应用的快速迭代开发。
(2)Element Plus / Pinia / Axios / Vue I18n / ECharts
Element Plus是基于Vue 3的UI组件库，提供表格、表单、对话框、导航等企业级后台管理场景的通用组件，可减少自定义UI开发量。Pinia是Vue 3的状态管理库，以简洁的API实现跨组件的全局状态共享。Axios是基于Promise的HTTP客户端，支持请求/响应拦截器，可用于统一附加认证Token与处理错误响应。Vue I18n是Vue生态的国际化解决方案，通过JSON资源文件管理多语言文本，支持运行时的语言动态切换。ECharts是开源数据可视化图表库，提供折线图、柱状图、饼图等常见图表类型，用于管理端仪表盘页面展示统计数据。
### 2.4.3  模型训练与部署
(1)模型训练
以 PyTorch 作为主要深度学习框架，其动态计算图特性便于调试与实验迭代。训练采用配置文件驱动实验管理，将模型类型、数据集路径、优化器、学习率调度器、批大小、训练轮数等参数统一管理。优化器可选择 AdamW、Adam、SGD、RAdam 等，学习率调度器支持 CosineAnnealing、CosineAnnealingWarmRestarts、StepLR、ReduceLROnPlateau、Poly 等策略。早停机制在验证集性能不再提升时自动终止训练，防止过拟合；TensorBoard 用于可视化训练损失与验证指标的变化趋势。针对变化检测中常见的类别不平衡问题，采用 BCE-Dice Loss 将BCE(Binary Cross Entropy)损失与 Dice(Dice Similarity Coefficient)损失结合，在优化像素级分类精度的同时提升预测区域与真实标签的空间重叠度。
(2)模型部署
模型推理服务基于 Flask 构建，以独立微服务形式部署，与业务层解耦。将模型推理抽离为独立服务的优势在于：GPU 计算不阻塞业务请求，推理服务可独立扩展与部署，模型版本迭代不影响业务层逻辑。服务端在数据库中注册模型名称与推理服务地址，实现模型服务的动态接入，新增模型无需修改业务层代码。
# 3  模型训练与性能分析
## 3.1  训练设置
### 3.1.1  CAU-FLOOD 数据集
CAU-FLOOD 数据集是一个专门用于洪水检测的跨模态遥感数据集，由灾前 Sentinel-2 光学影像与灾后 Sentinel-1 SAR 影像构成，覆盖中国、孟加拉国、澳大利亚、加拿大和德国等地 18 个研究区域，总面积达 95,142 平方公里。Sentinel-1 为欧空局哥白尼计划的 C 波段 SAR 卫星，具备穿透云雨的微波成像能力；Sentinel-2 为同计划的多光谱光学卫星，提供高分辨率地表光谱信息。二者在成像机理上互补，为跨模态洪水变化检测提供了数据基础。
各区域的地理分布如图 3.1 所示，影像获取日期与区域信息如表 3.1 所示。从区域分布来看，训练区域涵盖干旱区(南澳大利亚 roi1、roi2)、河口三角洲(澳大利亚 roi3)、河流冲积平原(中国渭河流域 roi11、洞庭湖流域 roi13)以及湖泊流域(中国鄱阳湖流域 roi14—roi16)等多种地貌类型，测试区域则选取了河流型(roi4)与湖泊型(roi17)两类典型洪水场景。
![图3.1  CAU-FLOOD 数据集区域地理分布](../pictures/4.jpg)
表3.1  CAU-FLOOD 数据集区域分布表
| 区域 | 所在地 | Sentinel-2 日期(灾前) | Sentinel-1 日期(灾后) |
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
数据集按地理区域划分为训练集和测试集两部分，二者在空间上完全不重叠，确保评估结果的客观性。训练集包含 16 个区域(roi1—roi3、roi5—roi16、roi18)，覆盖干旱区、河流平原与湖泊流域等多种洪水易发场景；测试集包含 2 个区域roi4(澳大利亚威尔逊斯河盆地，河流型洪水)与 roi17(中国鄱阳湖流域，湖泊型洪水)，分别代表两种典型的洪水淹没形式。在此基础上，从训练集的 16 个区域中随机抽取 14 个区域作为训练数据、剩余 2 个区域作为验证数据，按区域而非按影像块划分，避免同一地理位置的相邻影像块同时出现在训练集与验证集中导致信息泄露。最终训练集包含 14,641 张 256×256 的影像块，验证集包含 1,830 张，测试集包含 1,831 张。
### 3.1.2  数据预处理
数据集已按区域预切分为 256 × 256 的影像块。数据根目录下按训练集、验证集和测试集分别组织为 train、val、test 三个子目录，各子目录对应一个同名的 txt 文件列表，子目录内均包含 A(灾前光学)、B(灾后 SAR)和 label(变化标签)三个文件夹。光学影像与 SAR 影像均以 RGB 格式读取，标签以灰度格式读取。所有影像加载时统一处理，训练集数据增强策略如表 3.2 所示，验证集和测试集不做数据增强。
表3.2  数据增强策略表
| 操作 | 作用 | 参数 |
|------|------|-------------|
| 图像读取 | 加载影像与标签 | 光学与 SAR：RGB；标签：灰度单通道 |
| 尺寸调整 | 统一输入尺度 | 缩放至 256 × 256 像素 |
| 张量转换 | 转换为 PyTorch 张量 | ToTensor，像素值映射至 [0, 1] |
| 归一化 | 统一量纲，加速收敛 | 基于数据集各通道均值与标准差进行归一化 |
| 随机水平翻转 | 增强方向不变性 | 启用概率 50% |
| 随机垂直翻转 | 增强方向不变性 | 启用概率 50% |
| 随机旋转 | 增强旋转不变性 | 随机 90°/180°/270° |
| 随机裁剪缩放 | 增强尺度鲁棒性 | 缩放范围 [1.0, 1.2] 后随机裁剪|
| 随机模糊 | 增强噪声鲁棒性 | 高斯模糊，半径随机 |
| 色彩抖动 | 增强色彩不变性 | 亮度/对比度/饱和度/色调 ±0.3 |
### 3.1.3  损失函数
交叉熵(Cross Entropy Loss)是分类任务中常用的损失函数，能够有效引导模型学习，通过最小化预测误差来优化模型性能。其计算公式如下：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>C</mi><mi>r</mi><mi>o</mi><mi>s</mi><mi>s</mi><mi>E</mi><mi>n</mi><mi>t</mi><mi>r</mi><mi>o</mi><mi>p</mi><mi>y</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0003D;</mo><mo>&#x02212;</mo><munderover><mo>&#x02211;</mo><mrow><mi>c</mi><mo>&#x0003D;</mo><mn>1</mn></mrow><mrow><mi>M</mi></mrow></munderover><msub><mi>y</mi><mrow><mi>o</mi><mo>&#x0002C;</mo><mi>c</mi></mrow></msub><mi>log</mi><mo stretchy="false">&#x00028;</mo><msub><mi>p</mi><mrow><mi>o</mi><mo>&#x0002C;</mo><mi>c</mi></mrow></msub><mo stretchy="false">&#x00029;</mo></mrow></math>
其中，M 是类别的数量，y_{o,c} 是真实标签的独热编码形式，如果样本属于类别 c 则为 1，否则为 0；p_{o,c} 是模型预测样本属于类别 c 的概率。当模型的预测接近真实标签时，损失会减小，从而不断提升预测的准确性。
Dice 损失(Dice Loss)是一种衡量两个样本相似性的度量函数，基于 Dice 系数(Dice Coefficient)来计算。Dice 系数是一种集合相似度度量函数，取值范围在 0 到 1 之间，取值越大表示两个样本越相似，其定义如下：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>D</mi><mi>i</mi><mi>c</mi><mi>e</mi><mo stretchy="false">&#x00028;</mo><mi>A</mi><mo>&#x0002C;</mo><mi>B</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mfrac><mrow><mn>2</mn><mo>&#x02223;</mo><mi>A</mi><mo>&#x02229;</mo><mi>B</mi><mo>&#x02223;</mo></mrow><mrow><mo>&#x02223;</mo><mi>A</mi><mo>&#x02223;</mo><mo>&#x0002B;</mo><mo>&#x02223;</mo><mi>B</mi><mo>&#x02223;</mo></mrow></mfrac></mrow></math>
其中，|A∩B| 表示集合 A 和 B 之间交集的元素个数，|A| 和 |B| 分别表示集合 A 和 B 的元素个数。分子中的系数 2 是为了在分母中避免重复计算 A 和 B 之间的共同元素。在图像分割中，A 通常代表预测的分割结果，B 代表真实的分割标签。Dice 损失函数定义为：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>D</mi><mi>i</mi><mi>c</mi><mi>e</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0003D;</mo><mn>1</mn><mo>&#x02212;</mo><mi>D</mi><mi>i</mi><mi>c</mi><mi>e</mi><mo>&#x0003D;</mo><mn>1</mn><mo>&#x02212;</mo><mfrac><mrow><mn>2</mn><mo>&#x02223;</mo><mi>A</mi><mo>&#x02229;</mo><mi>B</mi><mo>&#x02223;</mo></mrow><mrow><mo>&#x02223;</mo><mi>A</mi><mo>&#x02223;</mo><mo>&#x0002B;</mo><mo>&#x02223;</mo><mi>B</mi><mo>&#x02223;</mo></mrow></mfrac></mrow></math>
Dice 损失鼓励模型学习减少预测分割与真实分割之间的差异，从而提高分割的准确性。由于 Dice 损失对不平衡数据集较为鲁棒，它在类别不平衡的图像分割任务中特别有用。
BCE-Dice Loss 将二元交叉熵损失与 Dice 损失进行加权组合，可在模型训练过程中同时优化分类准确率和分割精细度。总损失表示为：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>T</mi><mi>o</mi><mi>t</mi><mi>a</mi><mi>l</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0003D;</mo><mi>&#x003B1;</mi><mo>&#x000B7;</mo><mi>C</mi><mi>r</mi><mi>o</mi><mi>s</mi><mi>s</mi><mi>E</mi><mi>n</mi><mi>t</mi><mi>r</mi><mi>o</mi><mi>p</mi><mi>y</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0002B;</mo><mo stretchy="false">&#x00028;</mo><mn>1</mn><mo>&#x02212;</mo><mi>&#x003B1;</mi><mo stretchy="false">&#x00029;</mo><mo>&#x000B7;</mo><mi>D</mi><mi>i</mi><mi>c</mi><mi>e</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi></mrow></math>
对于二分类变化检测任务，M等于2，上式退化为二元交叉熵(BCE)损失。α 为两个损失的平衡系数，训练时四个模型均采用 α等于0.5，即 BCE 损失与 Dice 损失取均值。
### 3.1.4  评价指标
模型性能采用混淆矩阵派生指标进行量化评价。设 TP 为正确检测的变化像素数，TN 为正确识别的未变化像素数，FP 为误检像素数，FN 为漏检像素数，各指标定义如下。
准确率(Accuracy, Acc)反映整体分类正确性：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>A</mi><mi>c</mi><mi>c</mi><mi>u</mi><mi>r</mi><mi>a</mi><mi>c</mi><mi>y</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>T</mi><mi>N</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>T</mi><mi>N</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
精确度(Precision, Pre)衡量预测为变化区域的像素中真正为变化区域的比例，体现模型的误检控制能力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi></mrow></mfrac></mrow></math>
召回率(Recall)衡量真实变化区域中被正确检测出的比例，体现模型的漏检控制能力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
F1 Score 是 Precision 与 Recall 的调和平均数，综合反映模型在精确度与召回率之间的平衡性能：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>F</mi><mn>1</mn><mtext>&#x000A0;</mtext><mi>S</mi><mi>c</mi><mi>o</mi><mi>r</mi><mi>e</mi><mo>&#x0003D;</mo><mfrac><mrow><mn>2</mn><mo>&#x000D7;</mo><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x000D7;</mo><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi></mrow><mrow><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x0002B;</mo><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi></mrow></mfrac></mrow></math>
交并比(Intersection over Union, IoU)计算预测区域与真实区域交集与并集的比值，直接体现分割结果与真实标签的空间匹配程度，是变化检测任务中最核心的评价指标之一：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>I</mi><mi>o</mi><mi>U</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
在洪水变化检测任务中，洪水区域通常仅占影像总面积的较小比例，存在严重的类别不平衡问题。若模型将所有像素预测为未变化，仍可获得较高的 Accuracy，但实际检测能力为零。IoU 和 F1 Score 分别从空间重叠和综合平衡两个角度衡量模型对变化区域的检测能力，不受背景像素数量主导，因此比 Accuracy 更适合作为主要评价指标。
### 3.1.5  训练环境与配置
模型训练基于 Windows 11 操作系统，使用 NVIDIA RTX 4060 GPU 加速，Python 3.11 配合 PyTorch 2.6 构建训练流水线。详细的硬件与软件环境如表 3.3 所示。
表3.3  训练环境配置表
| 类型 | 配置 | 版本 |
|------|------|------|
| 操作系统 | Windows | 11 |
| CPU | AMD R7-7735H | — |
| 内存 | DDR5 | 16 GB |
| 显卡 | NVIDIA RTX 4060 | — |
| 显存 | GDDR6 | 8 GB |
| Python | — | 3.11 |
| CUDA | — | 12.1 |
| PyTorch | — | 2.6 |
| Torchvision | — | 0.22 |
| NumPy | — | 2.4 |
训练采用统一的超参数设置，所有模型使用相同的配置以保证对比公平性，具体如表 3.4 所示。
表3.4  训练参数配置表
| 参数 | 设置值 | 说明 |
|--------|--------|------|
| 输入图像尺寸 | 256 × 256 | 统一压缩至此分辨率 |
| 批大小 | 24 | 每次前向传播的样本数 |
| 训练轮数 | 150 | 完整遍历训练集的次数 |
| 优化器 | AdamW | 权重衰减解耦优化器 |
| 初始学习率 | 1 × 10⁻³ | 控制参数更新步长 |
| 权重衰减系数 | 0.05 | L2 正则化系数 |
| 学习率调度器 | CosineAnnealingWarmRestarts | 余弦退火与周期性重启 |
| 损失函数 | BCE-Dice Loss | BCE 与 Dice 的加权组合 |
| 早停 | 20 | 早停等待轮数 |
CosineAnnealingWarmRestarts 在每个周期内按余弦函数降低学习率，周期结束时重启至初始值，帮助模型跳出局部最优解。AdamW 通过将权重衰减与学习率解耦，在收敛稳定性上优于标准 Adam。早停机制在验证 IoU 连续 20 轮未提升时终止训练，防止过拟合。
## 3.2  训练过程与性能分析
### 3.2.1  训练过程概述
四个模型在 CAU-FLOOD 数据集上完成了完整训练，各模型的训练损失、验证损失与验证 F1 Score 随轮次的变化曲线如图 3.2 所示。训练过程整体呈现前期快速收敛、中后期逐步分化的趋势，BIT、FC-EF 和 HAFF 均收敛良好。
BIT 的训练损失与验证损失之间的差距在四者中最小，验证 F1 Score 呈震荡上升并达到最高水平，收敛效果最优。FC-EF 的收敛过程最为稳定，训练与验证损失全程同步平稳下降、未出现回升，但 F1 Score 上限略低于 BIT。HAFF 的收敛趋势与 FC-EF 相似，损失同步下降，但验证 F1 Score 在训练后半段仅保持平稳而非持续提升，最终未能超越 BIT 和 FC-EF 的水平。
DSIFN 的过拟合最为突出：训练损失持续下降至最低点，但验证损失在训练中后期出现明显回升，与训练损失走势分离；验证 F1 Score 在初期上升后趋于平缓，最终在四者中最低。
![图3.2  四个模型训练曲线](../pictures/15.png)
### 3.2.2  性能指标对比
四个模型在测试集(roi4 和 roi17)上的最终推理性能如表 3.5 所示。
表3.5  模型性能对比表
| 模型 | Acc(%) | Pre(%) | Recall(%) | F1 Score(%) | IoU(%) |
|------|------------|------------|------------|--------------|---------|
| BIT | 98.54 | 89.70 | 89.15 | 89.61 | 81.18 |
| FC-EF | 98.36 | 88.40 | 88.38 | 88.39 | 79.20 |
| HAFF | 97.71 | 85.44 | 87.56 | 86.49 | 76.19 |
| DSIFN | 97.13 | 87.52 | 76.59 | 81.69 | 69.05 |
从表 3.5 可见，四个模型在准确率上差距较小，而在更关注变化区域匹配程度的 IoU 与 F1 Score 上差异显著。BIT 在全部五项指标上均取得最优，IoU 达 81.18%，F1 Score 达 89.61%，精确度与召回率之间高度均衡。FC-EF 以 79.20% 的 IoU 和 88.39% 的 F1 Score 位居第二，各项指标与 BIT 的差距均在 2 个百分点以内。DSIFN 综合表现最差，IoU 仅 69.05%，召回率显著低于其他模型，反映其漏检问题较为突出。更深入的指标解读与排名分析见第 3.4 节。
## 3.3  结果可视化分析
### 3.3.1  四模型预测效果对比
图 3.3 以五列对比布局展示各模型的预测结果：第一列为灾前光学影像，第二列为灾后 SAR 影像，第三列为真实标签，第四至七列分别为 HAFF、DSIFN、FC-EF 和 BIT 的预测结果。图中白色表示正确检测的变化像素(TP)，黑色表示正确识别的未变化像素(TN)，红色表示误检像素(FP)，绿色表示漏检像素(FN)。
![图3.3  四个模型预测结果可视化](../pictures/16.jpg)
从图 3.3 可以观察到，BIT 模型的预测结果在多数样本上最接近真实标签。在大面积连通洪水区域(如图 3.3第二行)中，BIT 能够生成完整的变化区域预测，内部无明显空洞或边缘断裂，这得益于 Transformer 的全局上下文建模能力，自注意力机制使模型能够整合大面积洪水区域内部的异质性信息，抑制背景干扰。相比之下，FC-EF 整体轮廓正确但存在少量漏检空洞，DSIFN 则出现明显的边界收缩。在复杂地物边界场景(如图 3.3第四行)中，BIT 有效区分了真实洪水区域与建筑阴影等伪变化区域，HAFF 在此类场景下因位置注意力缺乏全局判别能力而产生较多误检。
FC-EF 的预测结果整体平滑，U-Net 的编码器-解码器结构对噪声具有天然抑制作用，但在狭窄支流等细节边界处存在过度平滑导致的漏检。HAFF 对显著变化区域响应较强，但边界处呈现锯齿状伪影。DSIFN 的漏检在四者中最多，边界处呈现明显的"收缩"现象，与其较低的召回率一致。
### 3.3.2  BIT 模型内部机制可视化
为理解 BIT 的预测机制，对模型内部的激活特征进行可视化分析，如图 3.4 所示。给定输入的光学与 SAR 影像，孪生全卷积网络生成高级特征图，Tokenizer 模块通过可学习的注意力池化将密集的像素级特征压缩为少量语义标记。Transformer 编码器在紧凑的标记空间中建模双时相间的时空上下文关系，生成的富含上下文的标记经解码器投影回像素空间，形成细化的特征图。对比原始特征图与细化特征图可以发现，BIT 能够有效提取与变化类别相关的语义概念(如水体区域、地物边缘)，并在细化特征中进一步突出变化相关区域。最后，预测头计算两时相细化特征之间的特征差异图像(FDI)，据此生成变化概率图。
![图3.4  BIT 模型网络可视化](../pictures/17.jpg)
## 3.4  综合性能评价
从 IoU 指标来看，四个模型可划分为三个梯队：BIT 以 81.18% 位居第一，FC-EF(79.20%)紧随其后构成第二梯队，HAFF(76.19%)和 DSIFN(69.05%)依次落后。
BIT 的 IoU 领先 FC-EF 约 2 个百分点，这一差距在像素级分割任务中具有实质意义，对应约 2.5% 的预测掩码与真实标签的空间重叠增益。结合其在精确度与召回率上的均衡表现(分别为 89.70% 和 89.15%)，BIT 是综合性能最优的模型。FC-EF 作为结构最简洁的基线模型，以纯 U-Net 架构取得了 79.20% 的 IoU，仅落后 BIT 不足 2 个百分点，在精度与效率之间实现了较好的折中，验证了编码器-解码器结构在变化检测任务中的基础有效性。
HAFF 的多尺度注意力融合设计虽在理论上具有处理异构数据的潜力，但实际 IoU 仅 76.19%，说明其位置注意力与多视角特征滤波的组合在跨模态场景中并未转化为有效的性能提升。DSIFN 表现最差，IoU 仅 69.05%，且召回率(76.59%)显著低于其他模型。
基于上述分析，本文选择 BIT 作为跨模态洪水变化检测系统的主要推理引擎。各模型性能对比如图 3.5 所示。
![图3.5  各模型性能对比柱状图](../pictures/18.png)
# 4  系统需求与架构设计
## 4.1  系统总体架构
为满足洪水变化检测的实际应用需求，系统采用分层架构设计，自上而下分为表现层、业务层、模型服务层与数据层，如图4.1所示。表现层与业务层以前后端分离模式部署，通过RESTful API(以下简称API)交互；模型服务层以独立微服务形式运行，与业务层通过HTTP解耦；业务层通过Spring Data JPA(以下简称JPA)与数据层交互完成数据持久化。各层职责单一、边界清晰，严格遵循上层依赖下层、下层对上层屏蔽实现细节的分层原则。
![图4.1  系统整体架构图](../output/diagrams/system_architecture.png)
(1)表现层
表现层包含用户端与管理端两个独立应用，分别面向普通用户和系统管理员，两者共享同一业务层。表现层负责界面渲染与用户交互，通过API调用业务层获取数据并展示结果，不处理业务逻辑。
(2)业务层
业务层是系统的核心枢纽，负责处理表现层发来的请求，协调推理任务的调度与数据持久化。认证授权与权限校验在业务层统一实施，业务层作为请求调度的唯一枢纽，天然适合集中管理这类横切关注点。业务层通过HTTP调用模型服务层执行推理，并通过WebSocket向表现层推送任务状态变更。
(3)模型服务层
模型服务层负责加载预训练模型并执行推理，作为独立微服务运行。将模型推理从业务层分离，避免GPU计算阻塞业务请求，同时推理服务可独立扩展。模型服务层不直接面向用户，仅通过HTTP响应业务层的调用。
(4)数据层
数据层基于MySQL关系型数据库，负责系统数据的持久化存储与管理。业务层通过JPA与数据层交互，表现层与模型服务层不具备数据访问权限。数据层包含user、admin_user、task、task_detail、task_detail_mark、model、api_key七张核心数据表。
## 4.2  系统需求分析
### 4.2.1  功能性需求
本系统面向跨模态遥感影像洪水变化检测场景，需同时支撑普通用户执行检测推理与管理员开展系统运维、数据审查两类核心活动。基于用户角色划分，将主要功能性需求分为用户端功能需求与管理端功能需求两大类，如图4.2所示。
![图4.2  系统功能需求用例图](../output/diagrams/use_case.png)
由图4.2可见，系统存在"普通用户"与"系统管理员"两类核心参与者。普通用户通过用户端完成注册登录、跨模态洪水变化检测、批量检测、任务历史查询、检测结果下载及API Key管理等操作；系统管理员通过管理端完成平台数据概览、用户管理、任务管理、审查标记、标记记录管理、模型配置及管理员管理等操作。两类角色的功能集彼此独立、权限隔离，共同构成完整的业务闭环。
(1)用户端功能性需求
表4.1  用户端功能性需求表
| 序号 | 角色 | 需求 | 需求依据 |
|:---:|:---|:---|:---|
| FR-U01 | 普通用户 | 用户注册与登录 | 身份标识与权限控制 |
| FR-U02 | 普通用户 | 跨模态洪水变化检测 | 简化人工比对流程 |
| FR-U03 | 普通用户 | 批量变化检测 | 快速处理多组影像 |
| FR-U04 | 普通用户 | 任务历史查询 | 查阅历史检测记录 |
| FR-U05 | 普通用户 | 检测结果预览与下载 | 比对并下载检测结果 |
| FR-U06 | 普通用户 | 国际化 | 提供多语言支持 |
| FR-U07 | 普通用户 | API Key生成与调用 | 便于第三方集成 |
跨模态洪水变化检测为系统最核心的用户端功能，用户需上传配对的灾前光学影像与灾后SAR影像，选择检测模型后，系统调用模型服务完成推理，返回变化掩码与热力图。批量检测在跨模态洪水变化检测基础上扩展了ZIP压缩包解析、子任务拆分、并发调度与结果打包能力。
(2)管理端功能性需求
表4.2  管理端功能性需求表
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
### 4.2.2  非功能性需求
非功能性需求从系统质量属性角度约束设计与实现，本系统从以下五个维度进行规范：
(1)性能
系统所有页面的加载时间不超过3秒，列表类数据接口支持分页以避免数据量增长时响应变慢。单次推理延迟不超过2秒，批量推理(20对影像)总耗时不超过3秒。推理任务提交后，前端通过WebSocket接收实时状态推送，无需轮询即可感知任务完成。模型推理依赖GPU加速，批量检测时支持多组影像一次前向传播完成推理。
(2)安全性
用户密码通过BCrypt算法哈希存储。系统采用JWT双体系认证，用户与管理员各自持有独立Token，Token中包含角色声明，业务层过滤器据此拦截越权请求，管理员路径拒绝普通用户Token访问。对外开放的推理接口通过API Key鉴权，与用户认证体系隔离。API Key完整值仅在创建时展示一次，列表查询返回脱敏格式。文件上传时校验格式，防止伪造扩展名攻击。
(3)可用性与可靠性
检测任务拥有明确的创建、处理中、已完成、失败四种状态，关键环节异常时任务正确迁移至失败状态并反馈原因。每个子任务独立处理，单个失败不影响同批次其他子任务。明细状态更新与主任务计数变更通过事务机制保证数据一致性。推理进度通过WebSocket实时推送，前端无需轮询即可感知任务完成。Flask模型推理服务通过模型缓存复用机制，减少重复加载开销。
(4)可维护性与可扩展性
管理员可通过管理端页面配置模型名称与推理服务地址，新增模型无需修改后端代码，系统支持动态接入。模型训练采用YAML配置文件驱动，新增实验只需编写配置文件，无需修改训练脚本。各服务模块(前端、后端、模型推理)可独立部署与更新，互不依赖。开发环境提供一键启动脚本，降低本地搭建成本。数据库表结构通过Java持久化API(JPA)自动同步，减少人工维护工作量。
(5)易用性
用户端与管理端分离为独立应用，各自针对目标用户群体设计导航与交互流程。用户端支持国际化，当前提供中英文两种语言，降低非中文用户的使用门槛。推理任务提交后通过进度条实时反馈处理进度，完成后在结果页展示变化掩码与热力图。关键操作均有即时反馈，服务异常时给出明确提示。开发环境提供一键启动脚本，降低本地部署复杂度。
# 5  系统详细设计与实现
## 5.1  通信与认证设计
### 5.1.1  层间通信
系统各层之间通过明确的通信协议进行数据交换。
(1)表现层与业务层之间以 REST API 作为主要通信方式。所有接口采用统一的 JSON 封装格式：正常响应包含业务状态码、状态描述与业务数据三个字段，分页接口附加分页元数据；错误响应保持同一结构，通过状态码区分业务异常与系统异常。认证信息通过 HTTP Authorization 请求头以 JWT Token 传递，具体的签发与校验机制在 5.1.4 节详述。
(2)业务层与数据层之间通过JPA通信，Repository接口封装SQL操作，事务由Spring声明式事务管理。
(3)业务层与模型服务层之间通过HTTP通信，基于Spring WebClient实现异步调用，具体见5.1.3节。
### 5.1.2  WebSocket实时推送
WebSocket通信基于Spring Reactive WebSocket实现，用于推理任务状态的实时推送。检测任务的状态机定义为：任务提交后进入待处理(PENDING)状态，开始推理时切换为处理中(PROCESSING)，推理完成后为已完成(COMPLETED)或失败(FAILED)。其时序逻辑如下：
(1)任务创建阶段：
用户提交检测任务，用户端通过REST API发送POST请求；业务层创建任务记录(状态为PENDING)，返回任务标识符作为确认。
(2)连接建立阶段
用户端获取任务标识符后，与业务层建立WebSocket连接(路径为/ws/tasks/{taskId})，连接URL携带任务标识参数。
(3)状态推送阶段
业务层异步调用模型服务层，任务状态由PENDING迁移至PROCESSING时，业务层通过WebSocket向该用户会话推送第一条进度消息；模型推理过程中，业务层视情况推送中间进度更新。
(4)完成通知阶段
模型推理完成后，业务层更新任务状态为COMPLETED或FAILED，保存结果文件路径，通过WebSocket推送最终状态消息；用户端收到消息后，自动更新任务列表并展开结果预览区域。
(5)连接断开阶段
用户退出登录或页面关闭时，用户端主动关闭WebSocket连接；业务层检测到连接断开后，清理对应的会话映射，避免内存泄漏。
上述时序确保了用户端在提交任务后仅需监听WebSocket消息即可感知任务全生命周期状态，无需以轮询方式反复查询业务层，降低了服务器负载与网络开销。
### 5.1.3  业务层与模型服务层通信
业务层与模型服务层之间采用HTTP协议通信，基于Spring WebClient实现异步非阻塞的HTTP调用。当用户提交检测请求时，业务层根据所选模型从数据库中查找对应的推理服务地址，向模型服务层发起POST请求并上传影像文件。模型服务层接收请求后加载对应预训练权重，执行推理并将结果返回业务层。单次推理返回包含变化掩码与热力图的JSON结构化数据，批量推理返回记录预测结果的ZIP压缩包。整个过程基于响应式流实现异步非阻塞调用，业务线程无需等待模型推理完成即可继续处理其他请求。
### 5.1.4  双体系JWT认证
本系统通过JJWT实现JWT的签发与验证，采用HMAC-SHA256签名算法，构建了用户和管理员两套独立的认证体系。成功登录后，业务层签发Access Token与Refresh Token，分别用于短周期请求鉴权与长周期免登录续期。
(1)用户体系
面向普通注册用户，独立存储于用户数据表。用户注册时密码经BCrypt加密存储。登录成功后，业务层签发Access Token(有效期24小时)与Refresh Token(有效期7天)。Access Token载荷中包含用户标识与角色声明(role=user)，用户端通过Authorization请求头自动附加到每次请求中；过期后用户端自动使用Refresh Token申请新的Access Token，无需用户重新登录。
(2)管理员体系
面向系统运维人员，独立存储于管理员数据表。管理员登录同样经BCrypt校验密码，登录成功后签发Access Token与Refresh Token，有效期与用户体系一致。Token载荷中声明role=admin。管理员登录接口独立为/admin/login，与用户登录路径/auth/login隔离。
(3)请求拦截与权限校验
业务层通过统一的JWT过滤器拦截请求：公开路径(/auth/login、/auth/register、/pictures/等)直接放行，其余路径校验Token签名与有效期。以/admin/开头的路径额外校验角色必须为admin，否则返回403 Forbidden。
双体系分离的设计优势在于：管理员与用户接口的鉴权策略各自独立，即使用户体系的Token被泄露，也无法通过角色校验访问管理端接口。同时统一的过滤器避免为两套体系分别编写鉴权逻辑，降低了维护成本。
### 5.1.5  API Key机制
API Key是一种接口访问凭证，用于在无用户交互场景下(如脚本、第三方系统)完成身份认证。本系统在JWT认证之外提供API Key机制，以支撑程序化调用需求。
用户在控制台页面可生成API Key，Key以sk-drawroi-为前缀拼接32位随机字符串构成。Key完整值仅在创建时展示一次，后续列表查询返回脱敏格式(前8位+星号+后4位)。第三方调用开放推理接口时将API Key附加于Api-Key请求头，业务层校验Key是否存在、是否启用及是否过期。该接口路径为/drawRoi，被列入JWT过滤器的公开路径，由API Key机制独立鉴权，与用户认证体系隔离。
## 5.2  表现层实现
### 5.2.1  用户端
用户端基于Vue 3组合式API与TypeScript构建，采用Vite作为构建工具，Element Plus作为UI组件库。路由由Vue Router管理，包含首页(/)、跨模态洪水变化检测(/edit)、批量检测(/batch-edit)、任务历史(/task-history)和控制台(/console)五个页面。状态管理采用Pinia，auth模块管理用户登录态与JWT Token，用户端请求通过Axios拦截器自动附加Authorization头。国际化基于vue-i18n，语言文本通过JSON资源文件管理，当前支持中英文两种语言。用户提交检测任务后，用户端与业务层建立WebSocket连接(路径为/ws/tasks/{taskId})，监听业务层推送的任务状态变更消息并更新界面进度条，任务完成后自动断开。
### 5.2.2  管理端
管理端与用户端共享技术栈，但作为独立应用构建和部署，拥有独立的入口文件与路由表。路由配置由导航守卫保护，未登录状态访问管理端任何页面均自动跳转至登录页。管理端包含仪表盘(/)、用户管理(/users)、任务管理(/tasks)、任务详情(/task/:id)、审核标记(/review)、标记管理(/marks)、模型管理(/models)和管理员管理(/admins)八个页面。仪表盘页面通过ECharts可视化展示用户量、任务量及任务状态分布。审核标记页面支持四图并列预览与标记操作。管理员认证信息存储于独立的Pinia store中，与用户端auth模块完全隔离。
## 5.3  业务层实现
### 5.3.1  Controller层与路由
业务层基于Spring Boot WebFlux构建，整体遵循Controller-Service-Repository三层架构。Controller层按功能模块划分路径：认证接口以/auth/为前缀，检测任务以/tasks/为前缀，管理端以/admin/为前缀。Controller层负责接收HTTP请求并参数校验，包含AuthController(用户认证)、AdminController(管理端接口)、TaskController(检测任务)、InferenceController(统一推理入口)、ModelController(模型列表)、ApiKeyController(API Key管理)和OpenApiController(对外推理接口)七个控制器。
### 5.3.2  Service层与文件存储
Service层封装业务逻辑，其中TaskService负责任务的创建、查询与删除，InferenceService负责与模型服务层的通信，TaskSimulator负责推理任务的异步调度与状态更新，FileService负责文件存储管理。Repository层基于Spring Data JPA操作MySQL数据库，通过接口方法命名自动生成查询。
文件存储各目录的说明如表5.1所示，uploads/ 下的临时文件在任务完成后自动清理。
表5.1  文件存储目录说明表
| 目录 | 存储内容 |
|------|---------|
| /pictures/opt/ | 光学影像 |
| /pictures/sar/ | SAR影像 |
| /pictures/result/ | 变化掩码 |
| /pictures/heatmap/ | 热力图 |
| uploads/temp/ | 批量检测临时解压 |
| uploads/temp/ | 批量结果打包 |
业务层通过WebFlux静态资源配置将/pictures/**映射至本地文件系统，用户端可直接通过URL访问所有已存储的文件。文件从上传到用户端访问的完整数据流如图5.1所示：用户或批量上传的影像经 FileService 转换为 WebP 后分别存入光学与 SAR 目录，TaskSimulator 读取预处理后的影像完成推理，将变化掩码与热力图写入对应结果目录，用户端通过静态资源映射从 /pictures/ 获取所有存储文件。
![图5.1  文件存储数据流图](../output/diagrams/file_storage.png)
### 5.3.3  过滤器与全局处理器
JWT认证过滤器根据请求路径分级处理：登录注册(/auth/)、静态资源(/pictures/)及开放API(/drawRoi)等公开路径直接放行，其余路径校验Token签名与有效期，/admin/ 路径额外校验管理员角色。全局异常处理器统一捕获各层抛出的异常，将业务异常与系统异常转换为一致的错误响应格式。此外，TaskProgressPublisher维护任务标识与WebSocket会话的映射关系，在任务状态变更时将更新消息推送至对应用户端会话，用户端无需轮询即可感知任务完成。上述组件与主链路的调用关系如图5.2所示。
![图5.2  业务层组件关系图](../output/diagrams/backend_components.png)
## 5.4  模型服务层实现
### 5.4.1  模型加载与路由
模型推理服务基于PyTorch与Flask构建，作为独立微服务运行。模型权重存放于predict_weights/{model_name}/目录，每个模型对应一个子目录，包含config.yaml(模型名称、图像尺寸)和best.pt(训练保存的最优权重)。推理接口采用Flask的URL路径参数机制，路由定义为/predict/<model_name>/<mode>，根据mode区分single(单次)与batch(批量)。服务收到请求后从URL中提取模型名称，首先检查对应模型是否已加载至显存或内存；若已存在则直接复用，否则从对应目录加载配置与权重至GPU显存(GPU可用时)或CPU内存并缓存。推理完成后模型保持加载状态，供后续请求复用。
### 5.4.2  推理流程与模型缓存
推理时，服务对输入影像执行缩放至目标尺寸、归一化至[-1,1]的预处理，送入模型进行前向传播。每次推理产生两个输出：二值变化掩码和概率热力图。模型输出两通道原始logits(通道0为非洪水区域，通道1为洪水区域)，分别经两条路径处理：对logits做argmax得到二值变化掩码，标明每个像素是否属于洪水区域；对Softmax归一化后的通道1概率图应用Jet色彩映射，洪水概率越高的区域越接近暖色(红)，概率越低的区域越接近冷色(蓝)，由此生成热力图。两者均以WebP格式编码返回。批量模式下，服务接收ZIP压缩包，解压后按文件名配对影像，将所有影像对一次性送入GPU前向传播，结果以ZIP包返回。模型复用机制同5.4.1节，推理完成后模型保持加载状态供后续请求复用。模型推理的完整流水线如图5.3所示。
![图5.3  模型推理流水线](../output/diagrams/inference_pipeline.png)
## 5.5  数据库设计
### 5.5.1  数据表总览
系统采用关系型数据库 MySQL，基于 InnoDB 存储引擎保障事务一致性和行级锁并发能力。数据库共设计七张核心数据表，按功能可分为三组：认证相关表(user、admin_user、api_key)、业务核心表(task、task_detail)和辅助管理表(task_detail_mark、model)。各表说明如表5.2所示。
表5.2  核心数据表
| 表名 | 分组 | 说明 |
|------|:----:|------|
| user | 认证 | 用户表 |
| admin_user | 认证 | 管理员表 |
| api_key | 认证 | API Key表 |
| task | 业务 | 任务表 |
| task_detail | 业务 | 任务明细表 |
| task_detail_mark | 辅助 | 标记记录表 |
| model | 辅助 | 模型配置表 |
各表的设计遵循第三范式(3NF)，消除了非主属性对候选键的传递依赖。实体间通过逻辑外键(即存储关联表主键的字段)建立引用关系，任务删除时级联清理关联的明细、标记记录及文件。认证组三张表共同支撑用户与管理员的身份认证及API密钥鉴权体系；业务组两张表构成任务从创建到完成的数据主链；辅助组两张表分别服务于审查标记与模型配置管理。
### 5.5.2  用户与管理员表
(1)用户表
用户表存储普通注册用户的基本信息，字段设计如表5.3所示。为兼容国际化用户，姓名拆分为名(first_name)和姓(last_name)，name 为全名。电子邮箱字段建立唯一性约束索引，在数据库层面保证用户邮箱的唯一性；密码字段仅存储 BCrypt 哈希密文，明文密码在任何环节均不落库，避免数据库泄露导致密码泄露。
表5.3  用户表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 用户标识，主键 |
| name | VARCHAR(100) | 姓名 |
| first_name | VARCHAR(50) | 名 |
| last_name | VARCHAR(50) | 姓 |
| email | VARCHAR(255) | 电子邮箱，唯一索引 |
| password_hash | VARCHAR(255) | 密码密文 |
| avatar_url | VARCHAR(500) | 头像链接 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |
(2)管理员表
管理员表存储管理员账户信息，字段设计如表5.4所示。用户表与管理员表独立设计，实现两套认证体系的物理隔离；role 字段区分管理员权限等级。
表5.4  管理员表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 管理员标识，主键 |
| name | VARCHAR(100) | 管理员姓名 |
| email | VARCHAR(255) | 电子邮箱，唯一索引 |
| password_hash | VARCHAR(255) | 密码密文 |
| avatar_url | VARCHAR(500) | 头像链接 |
| role | INT | 权限等级 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |
### 5.5.3  任务表、任务明细表与标记记录表
(1)任务表
任务表记录检测任务的基本信息，字段设计如表5.5所示。task_type 区分单图检测与批量检测两种模式；status 标记任务从待处理、处理中到完成或失败的状态流转；total_count 与 processed_count 配合实现进度追踪。
表5.5  任务表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 任务标识，主键 |
| user_id | BIGINT | 用户标识 |
| model_id | BIGINT | 模型标识 |
| name | VARCHAR(255) | 任务名称 |
| task_type | VARCHAR(20) | 任务类型 |
| total_count | INT | 总处理数 |
| processed_count | INT | 已完成数 |
| status | INT | 执行状态 |
| created_at | DATETIME | 创建时间 |
| completed_at | DATETIME | 完成时间 |
(2)任务明细表
任务明细表记录每个任务的详细信息和推理结果，字段设计如表5.6所示。opt_image_url 与 sar_image_url 分别存储输入的光学与 SAR 影像路径；result_url 与 result_heatmap_url 存储推理产出；error_message 记录任务失败原因，便于排查。
表5.6  任务明细表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 明细标识，主键 |
| task_id | BIGINT | 任务标识 |
| name | VARCHAR(255) | 名称 |
| opt_image_url | VARCHAR(500) | 光学影像路径 |
| sar_image_url | VARCHAR(500) | SAR影像路径 |
| result_url | VARCHAR(500) | 变化掩码路径 |
| result_heatmap_url | VARCHAR(500) | 热力图路径 |
| status | INT | 状态 |
| error_message | VARCHAR(1000) | 错误信息 |
| created_at | DATETIME | 创建时间 |
| completed_at | DATETIME | 完成时间 |
(3)标记记录表
标记记录表记录管理员的审查标记信息，字段设计如表5.7所示。
表5.7  标记记录表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 标记标识，主键 |
| task_detail_id | BIGINT | 任务明细标识 |
| task_id | BIGINT | 任务标识 |
| marked_by | BIGINT | 管理员标识 |
| remark | VARCHAR(500) | 备注 |
| created_at | DATETIME | 创建时间 |
### 5.5.4  模型配置表
模型配置表记录系统支持的 AI 模型配置，字段设计如表5.8所示。启用状态字段控制模型是否对用户可见；服务地址字段实现模型与部署地址的解耦，便于运维管理。
表5.8  模型配置表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 模型标识，主键 |
| name | VARCHAR(50) | 模型名称，唯一索引 |
| description | VARCHAR(255) | 描述 |
| endpoint_url | VARCHAR(500) | 服务地址 |
| status | INT | 启用状态 |
| batch_size | INT | 批处理大小 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |
### 5.5.5  API Key 表
API Key 表记录用户的 API 密钥信息，字段设计如表5.9所示。密钥值格式为 sk-drawroi- 前缀加 32 位随机字符串，创建时返回完整密钥，后续查询仅展示掩码值。校验时检查启用状态，每次校验通过后更新最后使用时间。
表5.9  API Key 表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 密钥标识，主键 |
| user_id | BIGINT | 所属用户标识 |
| key_value | VARCHAR(64) | 密钥值，唯一索引 |
| name | VARCHAR(100) | 密钥名称 |
| status | INT | 启用状态 |
| created_at | DATETIME | 创建时间 |
| last_used_at | DATETIME | 最后使用时间 |
### 5.5.6  表关系说明
数据库围绕"任务"为核心实体进行设计。用户表、任务表与任务明细表构成业务主链，用户发起检测任务，任务包含若干条待处理的影像对明细。标记记录表作为标记子表独立于任务明细表存在，将审查状态与检测结果分离，避免在主表中引入标记字段；管理员通过管理员表独立认证，与普通用户表物理隔离。模型配置表与 API Key 表作为配置类表独立存在，分别管理模型服务地址和用户密钥。整体设计满足第三范式要求，实体关系如图5.4所示。
![图5.4  数据库 ER 图](../output/diagrams/er_diagram.png)
## 5.6  核心业务流程
### 5.6.1  跨模态洪水变化检测
跨模态洪水变化检测是系统的核心业务功能，其流程如图5.5所示。用户进入检测页面后上传配对的灾前光学影像与灾后SAR影像，用户端校验文件格式与大小。用户选择模型后点击提交，用户端将影像文件通过POST请求发送至业务层。业务层创建任务记录，返回任务标识符，用户端据此建立WebSocket连接等待状态与结果推送。
![图5.5  跨模态洪水变化检测流程图](../output/diagrams/single_detection_flow.png)
任务创建后业务层异步启动推理调度：推理调度器从任务记录中取出文件路径与模型配置，通过HTTP接口将影像上传至模型服务层。模型服务层从权重目录加载预训练权重，对影像缩放至256×256像素并归一化后送入神经网络，推理完成后返回变化掩码与热力图。业务层保存结果至本地目录并更新数据库记录，任务状态迁移为已完成，通过WebSocket向用户端推送完成通知。用户端收到通知后自动展示检测结果。
### 5.6.2  批量检测
批量检测流程与跨模态洪水变化检测流程共享核心推理逻辑，差异体现在输入方式和推理模式上，如图5.6所示。
![图5.6  批量检测流程图](../output/diagrams/batch_detection_flow.png)
用户上传包含A/(灾前影像)和B/(灾后影像)两个子目录的ZIP压缩包，业务层解压后按文件名一一配对，为每对影像创建一条明细记录。
业务层根据模型的batch_size参数将明细记录分批，每批打包为临时ZIP发送至模型服务层。模型服务层一次性加载该批全部影像，单次前向传播处理多张影像并返回打包的结果ZIP。业务层解压结果ZIP，逐条更新明细状态。批量任务在所有明细处理完成后整体更新主任务状态，明细失败不影响同批次其他明细。进度条随完成数递增，用户端实时感知处理进度。
### 5.6.3  管理员审查标记
审查标记流程用于管理员对推理结果进行质量审查，如图5.7所示。系统支持管理员逐条复核检测结果中的变化掩码与热力图，对存在明显误检或漏检的记录添加标记，为模型优化提供人工反馈数据。
![图5.7  审查标记流程图](../output/diagrams/review_mark_flow.png)
操作时，管理员在管理端进入任务详情页，页面右侧列表展示该任务下的全部检测结果记录，每条记录附有灾前影像、灾后影像、变化掩码和热力图四张缩略图。
管理员逐条比对原始影像与检测结果，对存在明显错误的记录(如漏检洪水区域、误判山体阴影为水体等)单击标记开关，管理端调用标记接口完成操作。标记后业务层持久化该标记操作，管理端可再次点击取消标记。管理员也可在任务列表页批量勾选多个任务后执行批量标记操作。标记完成的记录可在标记管理页面汇总查看、按条件检索及打包导出。
# 6  系统部署与验证
## 6.1  开发环境与部署环境
### 6.1.1  开发环境
开发环境运行于 Windows 11 操作系统，基于第4章的分层架构与第5章的详细设计，将模型服务层、业务层、用户端与管理端四个服务以独立进程部署，各服务通过本地网络地址进行通信，便于并行开发与独立调试。各服务的运行端口与技术栈如表6.1所示。
表6.1  开发环境服务配置表
| 服务名称 | 运行端口 | 技术栈 |
|:---------|:--------:|:------|
| 模型服务层 | 5000 | PyTorch + Flask |
| 业务层 | 8080 | Spring Boot WebFlux |
| 用户端 | 5173 | Vue 3 + Vite |
| 管理端 | 5174 | Vue 3 + Vite |
用户端与管理端向 http://localhost:8080 发送 API 请求，业务层通过 http://localhost:5000 调用模型推理接口。该配置确保了各层在开发阶段的逻辑隔离，同时保留了本地联调的便利性。
模型服务层的依赖管理采用 uv(基于 Rust 构建的 Python 包管理器)。uv 通过统一的 lock 文件锁定依赖版本，确保不同开发机器上可复现一致的运行环境，同时其依赖解析与安装速度远快于传统的 pip 方案。项目根目录下的 pyproject.toml 声明运行 Flask 推理服务所需的 PyTorch、Flask 等包，执行 uv sync 即可自动创建隔离虚拟环境并安装全部依赖。训练的硬件与软件环境已在第3.1.5节给出，此处不再赘述。
### 6.1.2  部署环境
由于本地 GPU 显存不足以支撑多用户并发推理，生产环境将模型服务层单独部署于趋动云 GPU 服务器(面向 AI 训练的云 GPU 平台)，其余服务部署于同一台主服务器上，以 docker-compose 统一编排，Nginx 作为反向代理网关承担 SSL 终结、静态资源托管与请求路由分发职责。
模型服务层运行于趋动云 GPU 服务器，基于 uv 管理依赖，以 Flask 开发服务器运行，对外暴露 5000 端口。主服务器上，业务层、MySQL 数据库、用户端、管理端与 Nginx 由 docker-compose 统一编排。业务层采用多阶段 Docker 构建：先以 Maven 镜像编译源码并打包为 fat JAR(内含所有依赖，可直接通过 java -jar 启动)，再将打包产物注入精简 JRE 镜像运行，监听 8080 端口；用户端与管理端分别构建为静态资源文件，由 Nginx 镜像统一托管；MySQL 作为独立数据层运行，连接信息通过 Docker 环境变量注入。
Nginx 作为统一入口网关，对外暴露 80 与 443 端口，HTTP 请求自动重定向至 HTTPS，SSL 证书由阿里云签发，挂载至 Nginx 容器中。Nginx 依据请求路径将流量路由至对应的上游服务：用户端与管理端的静态页面、业务层的 API 接口。业务层通过 HTTP 调用趋动云上的模型服务层进行推理。前端静态资源启用 gzip 压缩与长期缓存策略，以降低带宽消耗并提升加载速度。部署拓扑如图6.1所示。
![图6.1  生产环境部署拓扑图](../output/diagrams/deploy_topology.png)
## 6.2  功能测试
### 6.2.1  用户端
依据第 4.2.1 节定义的用户端功能性需求，用户注册与登录(FR-U01)的测试用例见表 6.2，跨模态洪水变化检测及结果预览下载(FR-U02、FR-U05)见表 6.3，批量检测(FR-U03)见表 6.4，任务历史查询(FR-U04)见表 6.5。国际化(FR-U06)与 API Key 管理(FR-U07)的测试在非功能性测试的兼容性与安全性测试中覆盖。
表6.2  用户注册与登录模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-01 | 用户注册—正常流程 | 提交有效邮箱、密码与昵称的注册请求 | 注册成功，跳转至登录页面 | 符合预期 |
| TC-02 | 用户注册—邮箱格式校验 | 提交不符合邮箱格式规范的注册请求 | 前端拦截并提示格式错误，阻止请求提交 | 符合预期 |
| TC-03 | 用户注册—重复注册拦截 | 使用已注册邮箱再次提交注册请求 | 后端返回邮箱已存在状态码，前端弹窗提示 | 符合预期 |
| TC-04 | 用户登录—Token 签发 | 使用正确邮箱与密码提交登录请求 | 后端签发 JWT Token，前端完成本地存储 | 符合预期 |
| TC-05 | 用户登录—Token 过期处理 | 使用过期 Token 访问受保护接口 | 后端返回 401 未授权状态码，前端自动跳转登录页 | 符合预期 |
表6.3  跨模态洪水变化检测模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-06 | 影像上传—格式校验 | 分别上传 JPG、PNG、TIF、WebP 格式影像文件 | 四种格式均通过校验，进入模型选择阶段 | 符合预期 |
| TC-07 | 影像上传—大小限制 | 上传超出尺寸阈值的单张影像文件 | 前端提示文件大小超限，阻止上传 | 符合预期 |
| TC-08 | 模型选择与切换 | 依次选择四种集成模型提交检测请求 | 系统正确加载对应权重并返回推理结果 | 符合预期 |
| TC-09 | 推理进度与结果展示 | 上传有效影像并提交检测请求 | WebSocket 推送进度更新，完成后四图并列展示 | 符合预期 |
| TC-10 | 结果下载 | 触发掩码图与热力图的下载请求 | 浏览器触发下载，文件内容与原图一致 | 符合预期 |
表6.4  批量检测模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-11 | ZIP 格式校验 | 上传非 ZIP 后缀的压缩包文件 | 前端提示仅支持 ZIP 格式，阻止上传 | 符合预期 |
| TC-12 | 目录结构校验 | 上传缺失 A/B 子目录结构的 ZIP 包 | 前端解压校验失败，返回目录结构不符合规范提示 | 符合预期 |
| TC-13 | 批量推理与进度推送 | 上传包含 20 对影像的 ZIP 压缩包 | 约 2.5 秒内完成全部推理 | 符合预期 |
| TC-14 | 结果打包下载 | 批量任务完成后触发打包下载请求 | 前端 ZIP 打包成功，文件数量与任务数一致 | 符合预期 |
表6.5  任务历史模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-15 | 分页查询 | 任务总量 1000 条，选择每页 12 条，请求第 5 页 | 正确返回第 49–60 条记录，响应时间 ≤ 200 ms | 符合预期 |
| TC-16 | 任务类型筛选 | 切换选项卡至"单图检测" | 仅展示单图检测类型的任务 | 符合预期 |
| TC-17 | 结果回显与再下载 | 触发历史任务详情查看请求 | 正确加载四图预览，支持结果文件再次下载 | 符合预期 |
### 6.2.2  管理端
依据第 4.2.1 节定义的管理端功能性需求，平台数据概览(FR-A02)、用户管理(FR-A03)、检测结果审核(FR-A05)、标记记录管理(FR-A06)及模型管理(FR-A07)的测试用例见表 6.6。管理员登录(FR-A01)、任务管理(FR-A04)与管理员管理(FR-A08)的验证分别在安全性测试及管理端各功能模块的集成测试中完成。
表6.6  管理端功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-18 | 数据概览统计 | 管理员身份登录后进入仪表盘页面 | 正确展示总用户数、总任务数、进行中、已完成及模型使用排行等图表 | 符合预期 |
| TC-19 | 用户列表查询 | 提交包含用户邮箱关键字的搜索请求 | 表格实时过滤，仅匹配关键字 | 符合预期 |
| TC-20 | 审查标记 | 进入任务详情页提交标记错误请求并填写备注 | 任务标记状态置为已标记，生成标记记录 | 符合预期 |
| TC-21 | 标记记录导出 | 勾选 3 条标记记录后触发批量导出请求 | 生成包含缩略图与元数据的 ZIP 压缩包 | 符合预期 |
| TC-22 | 模型启禁用 | 在模型管理页将 BIT 设为禁用状态 | 用户端模型列表不再显示 BIT | 符合预期 |
综合上述测试结果，用户端 7 项需求(FR-U01 至 FR-U07)与管理端 8 项需求(FR-A01 至 FR-A08)的全部功能测试均通过，系统功能正确性与交互完整性得到验证。
## 6.3  非功能性测试
### 6.3.1  性能测试
性能测试关注推理延迟与 WebSocket 推送实时性，测试结果如表6.7所示。各项测试重复 10 次取均值作为最终结果。推理延迟测试通过用户端的 API Key 接口直接调用模型服务，绕过前端与 WebSocket 层，测量从请求提交到结果返回的耗时：256×256 输入的单张推理平均耗时约 1.2 秒，批量检测(20 对影像)总耗时约 2.5 秒。WebSocket 推送延迟从任务创建完成到任务完成的端到端耗时与单次推理时间基本一致，平均约 1.2 秒。
表6.7  性能测试用例
| 测试编号 | 测试项 | 测试条件与步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| Perf-01 | 单次推理延迟 | 上传 256×256 影像对，记录提交至结果返回时间 | 平均延迟 ≤ 2 秒 | 平均约 1.2 秒，符合预期 |
| Perf-02 | 批量推理吞吐 | 上传 20 对影像的 ZIP 压缩包 | 总耗时 ≤ 3 秒 | 约 2.5 秒，符合预期 |
| Perf-03 | WebSocket 推送延迟 | 记录任务创建成功到任务完成的时间 | 延迟与单次推理时间相近 | 平均约 1.2 秒，符合预期 |
### 6.3.2  安全性测试
安全测试重点验证认证授权机制与输入防御能力，测试结果如表6.8所示。文件上传方面，前端对图片格式(仅允许 JPG、PNG、TIF、WebP)及大小(不超过 20 MB)进行校验，不合法文件在上传阶段即被拦截。JWT 双体系认证方面，用户 Token 访问管理员路径返回 403，管理员 Token 不受影响；签名被篡改或过期的 Token 在后端过滤器层被拒绝。API Key 鉴权方面，对外推理接口 /drawRoi 仅依据 Api-Key 请求头鉴权，不合法或已删除的 Key 无法通过校验。密码存储方面，密码在前端经 BCrypt 加密后传输至后端，后端仅存储密文，明文密码不在任何日志或响应中出现。
表6.8  安全性测试用例
| 测试编号 | 测试项 | 测试条件与步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| Sec-01 | JWT 角色隔离 | 使用用户 Token 访问 /admin/ 路径 | 返回 403 禁止访问 | 符合预期 |
| Sec-02 | JWT 签名校验 | 提交被篡改签名的 Token | 返回 401 未授权 | 符合预期 |
| Sec-03 | JWT 过期处理 | 使用已过期的 Access Token 访问受保护接口 | 返回 401，前端自动跳转登录 | 符合预期 |
| Sec-04 | API Key 隔离 | 使用合法 API Key 访问 /drawRoi | 正常完成推理并返回结果 | 符合预期 |
| Sec-05 | API Key 删除 | 使用已删除的 API Key 访问接口 | 返回 401 禁止访问 | 符合预期 |
| Sec-06 | 批量检测 ZIP 格式校验 | 上传非 ZIP 格式压缩包 | 前端拦截并提示格式错误 | 符合预期 |
| Sec-07 | 密码密文存储 | 注册后查询数据库密码字段 | 字段存储为 BCrypt 密文，明文不可恢复 | 符合预期 |
### 6.3.3  兼容性与易用性测试
本项验证系统在不同运行环境下的表现及用户交互的友好程度，测试结果如表6.9所示。浏览器兼容性方面，系统在 Chrome 120+、Edge 120+ 两款主流浏览器上均正常显示，所有交互功能可用。国际化方面，中英文切换响应即时、无布局错位，所有页面文案均正确加载对应语言资源。异常场景反馈方面，网络中断、服务超时等异常情况下前端均给出明确提示而非白屏，推理失败的任务正确迁移至 FAILED 状态并在前端显示错误原因。
表6.9  兼容性与易用性测试用例
| 测试编号 | 测试项 | 测试条件与步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| Comp-01 | Chrome 浏览器 | 在 Chrome 120+ 中打开系统全部页面 | 布局正常，功能可用 | 符合预期 |
| Comp-02 | Edge 浏览器 | 在 Edge 120+ 中打开系统全部页面 | 布局正常，功能可用 | 符合预期 |
| Comp-03 | 中英文切换 | 分别在中文和英文界面执行核心操作流程 | 所有文案正确切换，无截断或重叠 | 符合预期 |
| Comp-04 | 错误提示反馈 | 模拟网络中断后提交检测请求 | 前端给出明确网络异常提示，非白屏 | 符合预期 |
| Comp-05 | 任务失败反馈 | 向推理服务发送格式错误的影像数据 | 任务标记为 FAILED，显示具体失败原因 | 符合预期 |
## 6.4  测试结论
综合功能测试(第6.2节)与非功能性测试(第6.3节)的结果，系统在第4章定义的全部需求上均达到了设计要求。
功能需求方面，用户端 7 项需求(FR-U01 至 FR-U07)的 17 条测试用例(TC-01 至 TC-17)和管理端 8 项需求(FR-A01 至 FR-A08)的 5 条测试用例(TC-18 至 TC-22)全部通过，覆盖了从注册登录、影像上传、模型推理、结果下载到管理员审查标记与模型管理的完整业务链路，功能正确性与交互完整性得到验证。
非功能需求方面，单次推理延迟约 1.2 秒，批量检测(20 对影像)约 2.5 秒，WebSocket 推送端到端耗时与推理时间一致，GPU 显存在每次推理后正常回收，达到预期的性能指标；JWT 双体系认证、API Key 隔离鉴权、前端文件格式校验及密码 BCrypt 加密存储均通过测试，满足安全要求；两款主流浏览器正常适配，中英文切换即时响应，异常场景均提供明确反馈。
综上，系统在功能完整性、推理性能、安全性及兼容性方面均通过测试验证。
# 7  总结与展望
## 7.1  总结
本研究围绕跨模态遥感影像洪水变化检测问题，从模型选型与评估、系统架构设计、平台实现三个维度展开研究，主要贡献如下：
(1)模型选型与评估
选取 BIT、FC-EF、DSIFN 和 HAFF 四种变化检测网络，在 CAU-FLOOD 数据集(18 个研究区域，共 18,302 张 256×256 影像块)上进行了统一训练与对比评估。在测试集上从准确率、精确度、召回率、F1 Score 和 IoU 五个维度进行量化分析，BIT 综合表现最优，因此被选为系统的主要推理引擎。
(2)系统架构设计
采用前后端分离的四层微服务架构。表现层由 Vue 3 + TypeScript 双前端应用构成，分别面向普通用户与系统管理员；业务层基于 Spring Boot WebFlux 响应式框架构建，实现了 JWT 双体系认证授权、WebSocket 实时状态推送和 WebClient 异步模型调用等核心能力；模型服务层以 PyTorch + Flask 构建独立推理服务，与业务层解耦。各层之间通过 REST API、WebSocket 与 HTTP 通信，形成了职责清晰、松耦合的系统架构。
(3)平台实现
系统定义了用户端七项、管理端八项功能性需求，围绕七张核心数据表构建了数据库模型，支撑了跨模态洪水变化检测、批量检测与审查标记三个核心业务流程。用户无需深度学习背景，通过 Web 界面即可完成检测操作，单次推理平均耗时约 1.2 秒，批量处理 20 对影像约 2.5 秒，WebSocket 实时推送使任务状态即时可见，降低了遥感影像分析的使用门槛。模型服务层部署于趋动云 GPU 服务器，其余服务以 Docker 容器化方案部署，经功能与非功能测试验证，系统在功能完整性、推理性能与安全性方面均达到设计要求，具备面向实际洪水监测场景的服务能力。
## 7.2  展望
尽管本研究已在模型性能与系统实现方面取得了一定成果，但当前系统仍存在输入尺度固定、数据来源单一、标注依赖人工以及离线检测为主等局限。以下从模型、数据、系统功能与应用拓展四个方向探讨后续改进思路：
(1)模型：支持任意尺寸输入、轻量化与半监督/自监督训练
当前系统固定输入尺寸为 256 × 256，高分辨率原始遥感影像需预先降采样，细节信息存在损失风险。在任意尺寸输入方面，可借鉴滑动窗口策略将高分辨率影像切分为固定尺寸的窗口分别推理，再拼接还原为完整结果。窗口之间可采用非重叠方式以保证计算效率，或采用重叠方式配合边界融合方法消除拼接伪影，常见的边界融合方法包括加权平均、高斯融合与羽化等，从而支持任意尺寸影像的直接推理。
在模型轻量化方面，针对 BIT 模型 Transformer 模块计算复杂度较高的问题，可探索基于知识蒸馏的师生网络压缩方案(以原始 BIT 为教师网络，训练轻量化的学生网络)，或采用 INT8/FP16 模型量化技术，在精度损失可控的前提下降低推理延迟。
洪水变化检测的像素级标注成本较高，大规模标注数据难以持续获取。半监督学习(如 FixMatch、Mean Teacher)可利用少量标注样本与大量未标注数据联合训练，充分挖掘未标注影像中的特征分布信息。自监督预训练(如 MAE)则通过在大规模无标注遥感影像上进行掩码重建预训练，使模型习得通用的地物表征能力，再在少量标注样本上微调，从而在标注稀缺的场景下仍能保持较高的检测精度。
(2)数据：引入多源数据集。 
CAU-FLOOD 数据集虽覆盖多个国家和地区，但样本量与场景多样性仍有局限。可引入 Sen1Floods11(Sentinel-1/2 配对数据，覆盖全球 11 个洪水事件)、WorldFloods(Sentinel-2 光学数据，全球多地区洪水标注)及 GFIM(Google Flood Inundation Mapping)等公开数据集，通过多数据集联合训练提升模型在不同地理区域与洪水类型上的泛化能力。
(3)系统功能：构建增量微调闭环。
当前管理员审查标记的结果已可通过导出功能供离线分析使用，但从标记数据的收集、筛选到模型再训练仍依赖人工操作，尚未形成端到端的自动化迭代闭环。基于增量学习的研究基础，可设计定期增量微调流程：按月或按季度从标记记录表中提取新增错误标记样本，与原始训练数据混合构成增量训练集，采用较低学习率对预训练 BIT 模型进行有限轮数的微调，以实现模型的持续进化。此外，大语言模型(Large Language Model)辅助标注功能可通过定制化的提示策略为管理员提供智能预标注建议，降低人工审查的认知负担。
(4)应用拓展：对接实时卫星数据流与 GIS 平台。当前系统主要面向离线批量检测场景，检测时效性受限于用户手动上传数据。洪水事件发生后，系统可通过 Copernicus Data Space Ecosystem 及 Google Earth Engine 等开放接口自动获取对应区域的灾后 SAR 影像与灾前光学影像，触发变化检测流程。检测结果以 GeoTIFF 或 Shapefile 格式输出后，可叠加至地理信息系统(GIS)平台进行空间分析(如淹没面积统计、受影响人口估算)，为应急管理部门提供可量化的决策支持数据。