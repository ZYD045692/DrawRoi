# 1  绪论
## 1.1 研究背景
洪水灾害是全球范围内发生频率最高、危害最严重的自然灾害之一[1]，因其影响范围广、突发性强，对人民生命财产安全和国民经济建设构成严重威胁。洪水监测的关键在于准确识别洪水淹没范围，即洪水水体的空间分布提取。传统洪水信息获取方式主要依赖实地调查与人工测绘，存在耗时长、覆盖范围有限、时效性不足等缺陷，难以满足大范围快速响应的需求。遥感技术以其覆盖范围广、重访周期短、不受地面通行条件限制等优势，为大尺度洪水监测提供了有效的数据支撑。
跨模态洪水淹没范围变化检测利用灾前与灾后遥感影像进行对比分析，以识别洪水淹没区域的空间范围。在实际应用中，洪水事件通常伴随持续阴雨天气与大面积云层覆盖，光学遥感影像此时难以获取清晰的地表信息。合成孔径雷达（SAR）工作于微波波段，具备穿透云层的能力，能够在恶劣天气条件下持续提供观测数据[2]。在SAR影像中，水体表面近似镜面反射，仅有少量信号返回雷达接收系统，呈现低后向散射特征；陆地表面则产生漫反射，后向散射信号较强。因此水体在SAR影像中呈暗色调，与陆地形成明显对比，为洪水信息提取提供了基础。
基于光学影像的洪水淹没范围变化检测起步较早，技术相对成熟。光学影像具有丰富的光谱信息和较高的空间分辨率，在晴空条件下能够清晰反映地物的空间分布。但光学波段较短，易受云、雨、霾等天气影响[3]，而洪水事件发生时云层覆盖频繁，严重制约了光学遥感的实际效能。SAR影像虽具备全天候优势，但同样存在固有局限：山体阴影等暗目标在影像上与水体特征相似，容易导致误检；此外相干斑噪声和地形引起的几何畸变也增加了影像解译的难度。
综上，光学影像与SAR影像各有优劣，单一模态难以完全满足洪水淹没范围变化检测的需求。将灾前光学影像的空间细节与灾后SAR影像的全天候观测能力结合，形成互补的跨模态检测方案，是当前洪水遥感监测的重要方向。
## 1.2 跨模态洪水淹没范围变化检测国内外研究现状
### 1.2.1 跨模态洪水淹没范围变化检测方法
跨模态洪水淹没范围变化检测利用灾前光学影像与灾后SAR影像进行对比分析，以识别洪水淹没区域的空间范围。两种传感器的成像机理存在本质差异：光学影像的像素值反映地物光谱反射率，SAR影像的像素值反映地物后向散射强度，二者物理含义不同，像素值无法直接比较。因此，跨模态洪水淹没范围变化检测的核心困难在于如何将不同模态的影像映射至共享特征空间进行差异判别[5]。
早期变化检测方法主要依赖图像代数运算、图像变换和分类后比较等技术[4]。图像差值法、比值法和变化向量分析通过直接比较双时相影像的像素值差异来识别变化区域；分类后比较法则先对各时相影像独立分类，再通过分类结果的空间叠加检测变化。这类方法以像素值可直接比较为前提。然而，光学与SAR影像的像素值物理含义不同，直接比对将产生大量伪变化，导致传统方法在跨模态场景下性能急剧下降。
深度学习的兴起为跨模态变化检测提供了端到端的解决思路,在高维特征空间而非像素空间进行差异判别，使异质数据的比对成为可能。现有跨模态洪水淹没范围变化检测深度学习方法可分为三条技术主线。
（1）早期融合方法
FC-EF将灾前光学影像与灾后SAR影像在通道维度拼接后输入单分支U-Net，依靠编码器在前几层隐式融合两个模态的特征[6]。UNet++_MSOF同样采用早期融合策略，将双时相影像拼接后输入改进的UNet++网络，通过融合多个侧边输出分支的预测结果来提升检测精度[7]。这类方法结构简洁、参数量小，但双时相影像在输入端即被合并，编码器无法为解码器提供单时相独立的原始特征用于变化图重建，导致检测结果中变化对象的边界完整性和内部紧凑性不足。
（2）双流架构与注意力融合方法
双流架构为光学和SAR影像分别配备独立的特征提取分支，保留各模态的原始信息后再进行差异判别。DSIFN在孪生编码器基础上引入通道注意力、空间注意力与深度监督机制[8]，有效解决了异构特征融合问题并增强了边界定位精度。CMCDNet针对洪水检测任务采用非对称双流编码器，在浅层通过门控融合动态调制模态响应权重，在深层通过跨模态自注意力捕获全局相关性[9]。HAFF通过多尺度卷积融合滤波器集成位置注意力与多视角特征提取，对异质数据具有较好的适应性[10]。
（3）Transformer全局上下文建模方法
CNN方法受限于卷积操作的局部感受野，难以建立像素间的长距离依赖关系。BIT通过语义标记（semantic tokens），即将密集像素特征压缩为少量可学习向量表示，压缩机制将像素级特征映射为少量语义标记，在紧凑的标记空间中利用Transformer[12]自注意力机制建模全局上下文关系，兼顾了全局建模能力与计算效率[11]。在多个变化检测数据集上，BIT以更低的参数量和计算量显著优于堆叠更多卷积层的纯CNN方法。此外，基于状态空间模型（State Space Model，如Mamba等线性注意力架构）的新方法也开始被引入变化检测领域，用更低的计算开销实现高效长距离时序建模[13]。
### 1.2.2 遥感洪水变化检测工程化应用研究
除模型算法本身的演进外，将变化检测方法从离线实验转化为可实际部署的应用系统，具有重要的实践意义。当前，多数跨模态洪水淹没范围变化检测研究停留在离线实验阶段,研究者使用本地数据独立完成模型训练、推理和结果可视化，整个流程中各个环节相互割裂，需要使用者具备深度学习框架操作和遥感影像处理的专业知识，非遥感专业人员难以直接使用。
在遥感影像智能解译的系统化方面，已有部分工作探索了基于Web的遥感影像处理与分析平台[14]。然而，这些平台大多面向通用遥感任务（如地物分类、目标检测），专门针对跨模态洪水淹没范围变化检测的工程化系统仍十分稀少。与通用遥感任务相比，跨模态洪水淹没范围变化检测在系统设计层面面临模型服务与业务解耦、跨模态数据输入与结果可视化设计、批量处理流程编排、检测结果审查与反馈闭环等挑战，这些内容将在第4章中具体展开。
综上，当前跨模态洪水淹没范围变化检测在工程化应用方面仍不够完善，面向非专业用户、集成多种主流变化检测模型、支持模型对比选优和检测结果交互式审查的Web平台相对有限。构建这样一个平台，对于降低遥感技术使用门槛、推动跨模态洪水淹没范围变化检测从学术研究走向实际应用具有重要意义。
## 1.3 论文主要工作
本文的主要工作是搭建了一个跨模态洪水淹没范围变化检测平台，便于非专业用户通过Web界面完成洪水变化检测，并在平台上集成了四种变化检测网络。具体包括以下三个方面：
（1）模型实验与结果分析
针对BIT双时相特征缺乏交互的问题，设计双时相门控模块（BGM）。将融入BGM的BIT命名为BIT-BGM，在CAU-FLOOD数据集上与FC-EF、DSIFN和HAFF进行对比评估。BIT-BGM的IoU达82.00，较原版BIT的81.14提升0.86%，性能全面领先，被选定为系统主要推理引擎。
（2）系统架构设计
采用前后端分离的四层架构，表现层中用户端与管理端独立，业务层基于响应式框架构建，模型服务层与业务层解耦，层间通过REST API与WebSocket通信。
（3）平台实现
围绕用户端与管理端功能性与非功能性需求设计数据库，支撑洪水检测、批量洪水检测与审查标记三个核心业务流程，经测试验证系统在功能完整性、推理性能与安全性方面均达到设计要求。
# 2  相关技术基础
## 2.1 变化检测的问题定义
变化检测可抽象为一个逐像素的二元分类问题：根据同一区域在不同时刻获取的观测数据，判断每个像素是否发生变化。其数学形式如下。
给定同一区域在不同时刻获取的两幅已配准（像素坐标与地理坐标对齐）观测数据，设其分别为<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>1</mn></msub></mrow></math>和<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>2</mn></msub></mrow></math>，地理区域为<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003A9;</mi><mo>&#x02282;</mo><msup><mi>&#x0211D;</mi><mn>2</mn></msup></mrow></math>，目标是学习一个二元标记函数将每个像素分类为变化或未变化：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>y</mi><mi>:</mi><mi>&#x003A9;</mi><mo>&#x02192;</mo><mo stretchy="false">&#x0007B;</mo><mn>0</mn><mo>&#x0002C;</mo><mn>1</mn><mo stretchy="false">&#x0007D;</mo></mrow></math>
<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>y</mi><mo stretchy="false">&#x00028;</mo><mi>i</mi><mo>&#x0002C;</mo><mi>j</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mn>1</mn></mrow></math>表示该位置发生变化，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>y</mi><mo stretchy="false">&#x00028;</mo><mi>i</mi><mo>&#x0002C;</mo><mi>j</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mn>0</mn></mrow></math>表示未变化。给定模型参数<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x00398;</mi></mrow></math>，变化检测通过最大化条件概率来估计最优标记：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mover accent="true"><mrow><mi>y</mi></mrow><mo>&#x0005E;</mo></mover><mo>&#x0003D;</mo><mi>arg</mi><msub><mo>max</mo><mrow><mi>y</mi></mrow></msub><mi>P</mi><mo stretchy="false">&#x00028;</mo><mi>y</mi><mo>&#x02223;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo></mrow></math>
在有监督学习中，利用标注数据集<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x1D49F;</mi></mrow></math>通过最小化损失函数优化模型参数：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><msup><mi>&#x00398;</mi><mo>&#x0002A;</mo></msup><mo>&#x0003D;</mo><mi>arg</mi><msub><mo>min</mo><mrow><mi>&#x00398;</mi></mrow></msub><munder><mo>&#x02211;</mo><mrow><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mo>&#x0002C;</mo><mi>y</mi><mo stretchy="false">&#x00029;</mo><mo>&#x02208;</mo><mi>&#x1D49F;</mi></mrow></munder><mi>L</mi><mo stretchy="false">&#x00028;</mo><mi>f</mi><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0002C;</mo><mi>y</mi><mo stretchy="false">&#x00029;</mo></mrow></math>
其中<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>f</mi><mo stretchy="false">&#x00028;</mo><mo>&#x000B7;</mo><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo></mrow></math>为参数化的变化检测模型，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>L</mi></mrow></math>为损失函数。在跨模态洪水变化检测中，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>1</mn></msub></mrow></math>为灾前光学影像，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>X</mi><mn>2</mn></msub></mrow></math>为灾后SAR影像，二者成像机理与数据分布存在本质差异，像素值不可直接比较。模型需分别对两种模态提取特征，映射至共享特征空间后进行比较判别：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>f</mi><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo>&#x0002C;</mo><msub><mi>X</mi><mn>2</mn></msub><mi>;</mi><mi>&#x00398;</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>g</mi><mo stretchy="false">&#x00028;</mo><msub><mi>&#x003C6;</mi><mn>1</mn></msub><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>1</mn></msub><mo stretchy="false">&#x00029;</mo><mo>&#x0002C;</mo><msub><mi>&#x003C6;</mi><mn>2</mn></msub><mo stretchy="false">&#x00028;</mo><msub><mi>X</mi><mn>2</mn></msub><mo stretchy="false">&#x00029;</mo><mo stretchy="false">&#x00029;</mo></mrow></math>
其中<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>&#x003C6;</mi><mn>1</mn></msub></mrow></math>、<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>&#x003C6;</mi><mn>2</mn></msub></mrow></math>分别为灾前与灾后观测数据的特征提取器，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>g</mi></mrow></math>为差异判别函数，输出每个位置的变化判别结果（即变化掩码）。
以下2.2节介绍本文实验涉及的四种变化检测网络，它们在特征提取与差异判别机制上代表不同的技术路线，为第3章的对比实验提供方法论基础。
## 2.2 变化检测模型介绍
跨模态洪水淹没范围变化检测的核心困难在于光学与SAR影像的成像机理不同，像素值无法直接比较。深度学习方法通过端到端的特征提取，在特征空间而非像素空间进行差异判别，是跨模态变化检测中广泛采用的技术路线。本文选取了四种变化检测模型进行对比训练与评估，它们在设计初衷与跨模态适应性上有所区别：FC-EF与DSIFN原为同模态变化检测模型，此处分别作为轻量级基线与深度监督双流架构的代表，被迁移至跨模态任务以表征参照性能；HAFF具备面向异质数据的注意力机制，BIT则以全局上下文建模能力对光学加SAR影像具有较好的适应性。以下分别介绍各模型。
（1）Fully Convolutional Early Fusion
FC-EF（Fully Convolutional Early Fusion）是一种基于U-Net[15]架构的全卷积神经网络。该模型采用早期融合策略，将双时相影像在通道维度拼接后输入单分支编码器-解码器网络。编码器通过卷积层与下采样提取多尺度特征；解码器通过转置卷积恢复空间分辨率，并引入跳跃连接（skip connections），将编码器浅层的细节特征与解码器深层的语义特征相融合，以恢复在下采样过程中丢失的精细空间信息，锐化变化目标的边界。FC-EF的核心特点在于结构简洁、参数量较小，适合作为轻量级基线模型。其网络结构如图2.1所示。
![FC-EF网络结构示意图](../pictures/FC-EF.png)
（2）Deeply Supervised Image Fusion Network
DSIFN（Deeply Supervised Image Fusion Network）是一种面向高分辨率遥感影像的变化检测网络。它采用全卷积双流架构与深度监督机制，以VGG16[16]的卷积层部分作为特征提取主干网络。模型通过两个结构相同、权重共享的独立编码器分支，分别提取双时相影像的深度特征，旨在克服早期融合方法无法有效保留单时相原始图像特征的问题，为后续变化图重建提供信息丰富的单时相特征。随后将提取的多级深度特征送入差异判别网络（DDN）进行变化检测。值得注意的是，该模型在设计时已考虑到原始图像特征与图像差异特征在特征空间中属于不同域，直接融合会带来异构性问题。为此，DSIFN在差异判别网络中引入了通道注意力与空间注意力模块，自适应地强调与变化检测相关的特征通道和空间位置，同时抑制无关信息，从而有效解决异构特征融合问题。此外，深度监督机制在差异判别网络的中间层引入辅助监督信号，直接将变化图损失传递至浅层，有效缓解了长程网络中的梯度消失问题，增强了变化边界的定位精度与变化对象的内部紧凑性。其网络结构如图2.2所示。
![DSIFN网络结构示意图](../pictures/10.png)
（3）Hierarchical Attention Feature Fusion
HAFF（Hierarchical Attention Feature Fusion）是一种基于U-Net扩展的层级注意力特征融合网络，面向同质与异质遥感图像的变化检测。其核心组件为多尺度卷积融合滤波器（MCFF），集成了位置注意力模块（PAM）和多视角特征滤波器块（MFFB）：位置注意力模块通过计算特征图任意两个空间位置之间的依赖关系，捕获全局上下文信息以增强感兴趣目标的特征表达；多视角特征滤波器块则通过不同池化方式（最大池化与平均池化）和不同卷积核大小，从多视角提取特征，提高变化区域的可区分性。在解码器端，HAFF采用层级监督策略，从不同解码层输出多级变化预测图。HAFF的多尺度注意力融合机制与层级监督策略对异构数据具有较好的适应性。其网络结构如图2.3所示。
![HAFF网络结构示意图](../pictures/img-1.jpg)
（4）Bitemporal Image Transformer
BIT（Bitemporal Image Transformer）是一种用于高分辨率遥感图像变化检测的深度学习模型。该模型通过利用Transformer架构的强大能力，有效地模拟了时空域内的上下文信息来识别和区分场景中感兴趣的变化。BIT模型的核心思想是将感兴趣的变化的高级概念通过少数几个视觉词，即语义标记（semantic tokens）来表示。
在BIT模型中，输入的双时相图像被表达为少量高级的语义标记，并通过Transformer编码器在紧凑的基于标记的时空中模拟上下文。这些学习到的富含上下文信息的标记随后通过Transformer解码器反馈到像素空间，以细化原始特征。BIT模型被整合到一个基于深度特征差异的CD框架中，其中CNN骨干网络（ResNet18[17]）用于从输入图像对中提取高级语义特征，然后通过语义标记器（Semantic Tokenizer，基于point-wise卷积和softmax空间注意力机制）将每个时间特征图转换为紧凑的语义标记集。这些标记随后被送入Transformer编码器以生成富含上下文信息的标记，再通过Transformer解码器将这些标记重新投影到像素空间，以增强原始像素级特征。最后，通过计算两个细化特征图之间的特征差异图像（FDI），并将它们送入一个浅层FCN（两层3×3卷积配合BatchNorm）以产生像素级变化预测。最后通过Softmax函数输出单通道的变化概率图，表示每个像素位置发生变化的置信度。其网络结构如图2.4所示。
![BIT网络结构示意图](../pictures/BIT.png)
## 2.3 系统开发相关技术
### 2.3.1 后端开发相关技术
（1）Spring Boot WebFlux
Spring Boot WebFlux是Spring生态中的响应式Web框架，基于Reactor库实现异步非阻塞I/O模型。与传统的Servlet阻塞式模型不同，WebFlux利用少量线程即可支撑大量并发连接，通过Mono和Flux两种响应式类型在不阻塞线程的前提下编排异步任务流。系统需频繁调用外部模型推理服务，推理过程中业务线程若被阻塞将严重影响吞吐量；WebFlux的异步非阻塞模型使业务线程在等待推理响应时可继续处理其他请求，显著提升了系统的并发处理能力，同时也为后续的WebSocket实时推送提供了统一的响应式编程模型。
（2）Spring Data JPA
Spring Data JPA是Spring生态中的数据持久化方案，通过Repository接口抽象数据库操作，底层基于JDBC完成MySQL数据库的连接管理。本系统的数据模型较为规整（七张表，表关系清晰），无复杂的多表联查或SQL优化需求，JPA的声明式查询方法足以覆盖全部数据访问场景；同时JPA的自动数据库表结构更新机制可依据实体类注解自动维护数据库表结构，开发阶段无需手动编写DDL脚本，减少了数据库Schema变更的人力维护成本。
（3）JSON Web Token
JWT是一种无状态的Token认证协议。服务端签发包含用户标识与权限声明的签名Token，客户端在后续请求中携带该Token完成身份验证，无需在服务端维护会话状态，载荷中可携带用户标识、角色等声明信息。选用JWT而非传统Session方案的核心原因在于：本系统存在用户与管理员两套独立的认证体系，JWT载荷中的角色声明（user/admin）可在Token层面天然区分两类用户，过滤器根据请求路径校验角色即可实现权限隔离；自包含的Token无需Redis等外部会话存储，降低了基础架构依赖。登录与注册场景下，用户密码通过SHA-256哈希后传输至服务端，服务端仅存储哈希值，防止敏感信息以明文形式泄露。
（4）Flask
Flask是Python生态中的轻量级Web框架，核心依赖少、启动迅速。本系统选择Flask而非Django等重型框架作为模型推理服务的HTTP包装层，原因在于推理服务的职责单一，仅接收影像数据、加载权重、执行前向传播并返回结果，无需ORM、表单验证等额外功能。Flask的轻量特性使得推理服务镜像体积小、启动速度快，也便于在GPU服务器上快速部署。配合业务层的Spring WebClient异步HTTP客户端，可在不阻塞业务线程的前提下完成远程推理调用。
（5）WebSocket
WebSocket是一种全双工通信协议，支持服务端主动向客户端推送消息。本系统在推理任务进度通知场景中选择WebSocket而非轮询或SSE（Server-Sent Events），主要理由如下：WebSocket的双向通信特性使客户端可在一对连接上完成任务监听与潜在的控制指令发送；Spring WebFlux为WebSocket提供了原生响应式支持，与服务端的异步推理调度模型自然衔接；与轮询方案相比，避免了频繁的HTTP请求开销，降低了数据库查询负载与服务端压力。
（6）SpringDoc OpenAPI
SpringDoc OpenAPI是基于Swagger注解的API文档自动生成工具，遵循OpenAPI 3.0规范。本系统前后端分离部署，前端团队需依赖接口文档进行联调开发，选择SpringDoc可在编译期根据控制器注解自动生成接口文档，避免手动维护API文档与代码实现不一致的问题。
### 2.3.2 前端开发相关技术
（1）Vue 3/TypeScript/Vite
Vue 3是一套用于构建用户界面的渐进式JavaScript框架，其Composition API以组合式函数（Composables）组织组件逻辑，便于将状态管理与副作用封装为可复用单元。TypeScript提供静态类型检查，在编译阶段捕获类型错误。Vite是基于浏览器原生ES模块的构建工具，开发阶段热更新速度快。同时Vue的单文件组件风格更适合表单驱动、表格展示密集的管理界面；Vite的即时冷启动和热模块替换特性提升了日常开发效率；TypeScript的接口定义能力使前后端API契约的维护更加可靠，请求与响应的数据结构可在编译阶段得到验证。
（2）Element Plus/Pinia/Axios/Vue I18n/ECharts
Element Plus提供了表单、表格、对话框、导航等企业级后台管理场景的通用组件，与Vue 3官方推荐的组件规范一致。选用Element Plus而非Ant Design Vue的原因在于其组件API更贴近HTML原生语义，学习成本较低，且按需引入机制对打包体积的控制更为友好。Pinia作为状态管理库，以简洁的API实现跨组件的全局状态共享。Axios作为HTTP客户端，其请求/响应拦截器机制便于统一附加JWT认证Token与集中处理业务层返回的错误状态码。Vue I18n通过JSON资源文件管理中英文多语言文本，支持运行时的语言动态切换，满足系统面向非中文用户的可访问性需求。ECharts提供折线图、柱状图、饼图等常见图表类型，用于管理端仪表盘页面展示用户量、任务量等统计数据的可视化。
### 2.3.3 模型训练与部署相关技术
（1）模型训练
以PyTorch作为主要深度学习框架。选型方面，PyTorch的动态计算图特性使其在模型调试与实验迭代上优于静态图框架（如TensorFlow 1.x），更适合学术研究场景下的快速原型验证。训练采用YAML配置文件驱动实验管理，将模型类型、数据集路径、优化器、学习率调度器、批大小、训练轮数等参数统一管理，新增实验只需编写配置文件，无需修改训练脚本。优化器可选择AdamW、Adam、SGD、RAdam等，学习率调度器支持多种策略：余弦退火（CosineAnnealing）、余弦退火周期性重启（CosineAnnealingWarmRestarts）、阶梯式衰减（StepLR）和多项式衰减（Poly）等。早停机制在验证集性能不再提升时自动终止训练，防止过拟合；TensorBoard用于可视化训练损失与验证指标的变化趋势。针对变化检测中常见的类别不平衡问题（洪水区域通常仅占影像的较小比例），采用BCE-Dice Loss将Binary Cross Entropy（BCE）损失与Dice Similarity Coefficient（Dice）损失结合，BCE损失侧重像素级分类精度，Dice损失关注预测区域与真实标签的空间重叠度，两者加权组合可在类别严重倾斜时仍维持有效的梯度信号。
（2）模型部署
模型推理服务基于Flask构建，以独立微服务形式部署，与业务层解耦。将模型推理抽离为独立服务的优势在于：GPU计算不阻塞业务请求，推理服务可独立扩展与部署，模型版本迭代不影响业务层逻辑。服务端在数据库中注册模型名称与推理服务地址，实现模型服务的动态接入，新增模型无需修改业务层代码。这种解耦设计也使得推理服务可以灵活部署于带有GPU的远程服务器，而业务层和前端则运行于成本较低的主服务器上。
# 3  跨模态洪水淹没范围变化检测模型设计与实验分析
## 3.1 CAU-FLOOD数据集
CAU-FLOOD数据集由长安大学等机构的研究人员于2023年发布[18]，是专门为跨模态洪水变化检测研究构建的大规模开源数据集。其核心特点在于输入数据的跨模态异构性：灾前影像采用Sentinel-2多光谱光学影像（含R、G、B及近红外波段，空间分辨率10米），提供丰富的地表光谱信息；灾后影像采用Sentinel-1 C波段SAR影像（VV极化模式，即雷达发射和接收均采用垂直极化波），利用微波穿透云雨的全天候成像能力获取洪水发生时的地表状况。在云层覆盖严重时，灾后的光学影像也被作为灾前影像的补充。两种传感器的成像机理互补，为跨模态洪水变化检测提供了数据基础。数据集覆盖中国、孟加拉国、澳大利亚、美国、加拿大和德国等国家共18个研究区域，总面积达95142平方公里。
各区域的地理分布如图3.1所示，影像获取日期与区域信息如表3.1所示。从区域分布来看，训练区域涵盖干旱区（南澳大利亚roi1、roi2）、河口三角洲（澳大利亚roi3）、河流冲积平原（中国渭河流域roi11、洞庭湖流域roi13）以及湖泊流域（中国鄱阳湖流域roi14—roi16）等多种地貌类型，测试区域则选取了河流型（roi4）与湖泊型（roi17）两类典型洪水场景。
![CAU-FLOOD数据集区域地理分布](../pictures/4.jpg)
CAU-FLOOD数据集区域分布表
| 区域 | 所在地 | Sentinel-2日期（灾前） | Sentinel-1日期（灾后） |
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
数据集按地理区域划分为训练集和测试集两部分，二者在空间上完全不重叠，确保评估结果的客观性。训练集包含16个区域（roi1-roi3、roi5-roi16、roi18），覆盖干旱区、河流平原与湖泊流域等多种洪水易发场景，共15231张256×256像素的图像切片；测试集包含2个区域（roi4的澳大利亚威尔逊斯河盆地与roi17的中国鄱阳湖流域），分别代表河流型与湖泊型两种典型洪水淹没形式，共3071张切片。在样本制作过程中，数据集剔除了不含洪水区域以及地形坡度大于5°的影像。本文使用该数据集对四种跨模态洪水变化检测模型进行统一的训练与评估，数据集已按区域划分好训练集和测试集，按区域而非按影像块划分，避免了同一地理位置的相邻影像块出现在不同数据划分中导致信息泄露。
## 3.2 BIT模型设计
在BIT中，双时相特征经由孪生Backbone提取后各自独立进入语义标记器，其间缺乏显式的特征交互。在光学与SAR跨模态场景下，二者成像机理不同，特征通道统计分布存在本质差异，若未对齐直接压缩为语义标记，Transformer编码器接收的实为模态未协调的标记表示，制约了变化检测精度。
针对该问题，本文在Backbone与语义标记器之间引入双时相门控模块（Bitemporal Gating Module, BGM），对双时相特征进行早期交互对齐。BGM的设计思想[19]为"利用对方特征引导自身特征对齐"，其机制继承自通道注意力中的squeeze-excitation范式[20]：通过全局池化获取单时相特征的通道统计量，经sigmoid映射为门控权重，对另一时相特征实施软调制。
BGM采用对称的双向调制结构，如图3.2所示。
![BGM模块结构示意图](../pictures/BGM.png)
以<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>2</mn></msub></mrow></math>调制<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>1</mn></msub></mrow></math>为例，首先对<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>2</mn></msub></mrow></math>做全局平均池化，压缩空间信息为通道描述子：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><msub><mi>g</mi><mn>2</mn></msub><mo>&#x0003D;</mo><mfrac><mn>1</mn><mrow><mi>H</mi><mo>&#x000D7;</mo><mi>W</mi></mrow></mfrac><munderover><mo>&#x02211;</mo><mrow><mi>i</mi><mo>&#x0003D;</mo><mn>1</mn></mrow><mi>H</mi></munderover><munderover><mo>&#x02211;</mo><mrow><mi>j</mi><mo>&#x0003D;</mo><mn>1</mn></mrow><mi>W</mi></munderover><msub><mi>F</mi><mn>2</mn></msub><mo>(</mo><mi>i</mi><mo>,</mo><mi>j</mi><mo>)</mo></mrow></math>
经sigmoid函数（记作<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003C3;</mi></mrow></math>）将<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>g</mi><mn>2</mn></msub></mrow></math>映射为门控权重<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>G</mi><mn>2</mn></msub><mo>&#x0003D;</mo><mi>&#x003C3;</mi><mo stretchy="false">&#x00028;</mo><msub><mi>g</mi><mn>2</mn></msub><mo stretchy="false">&#x00029;</mo><mo>&#x02208;</mo><msup><mrow><mo stretchy="false">(</mo><mn>0</mn><mo>,</mo><mn>1</mn><mo stretchy="false">)</mo></mrow><mrow><mi>B</mi><mo>&#x000D7;</mo><mi>C</mi></mrow></msup></mrow></math>。该权重各元素介于0到1之间，表示<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>2</mn></msub></mrow></math>对应通道的全局激活强度，值越大说明该通道信息对调制<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>1</mn></msub></mrow></math>越重要。随后，采用加法残差形式对<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>1</mn></msub></mrow></math>进行调制：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><msub><mover><mi>F</mi><mo stretchy="false">&#x007E;</mo></mover><mn>1</mn></msub><mo>&#x0003D;</mo><msub><mi>F</mi><mn>1</mn></msub><mo>&#x0002B;</mo><mi>&#x003B3;</mi><mo>(</mo><msub><mi>F</mi><mn>1</mn></msub><mo>&#x02299;</mo><msub><mi>G</mi><mn>2</mn></msub><mo>)</mo></mrow></math>
其中<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>&#x003B3;</mi></mrow></math>为可学习标量（两个方向共用），初始化为0，使训练起始点等同于原始BIT，调制效应随训练逐步激活。同时，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>1</mn></msub></mrow></math>的全局统计量也以相同方式调制<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>2</mn></msub></mrow></math>：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><msub><mover><mi>F</mi><mo stretchy="false">&#x007E;</mo></mover><mn>2</mn></msub><mo>&#x0003D;</mo><msub><mi>F</mi><mn>2</mn></msub><mo>&#x0002B;</mo><mi>&#x003B3;</mi><mo>(</mo><msub><mi>F</mi><mn>2</mn></msub><mo>&#x02299;</mo><msub><mi>G</mi><mn>1</mn></msub><mo>)</mo></mrow></math>其中<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>G</mi><mn>1</mn></msub></mrow></math>由<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>F</mi><mn>1</mn></msub></mrow></math>经池化与sigmoid生成，与<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>G</mi><mn>2</mn></msub></mrow></math>的计算方式相同。
调制完成后，两组特征各自经过<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mn>1</mn><mo>&#x000D7;</mo><mn>1</mn></mrow></math>卷积与批归一化进行通道重组与分布稳定，以消除调制可能引入的通道间不一致性：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><msubsup><mi>F</mi><mn>1</mn><mtext>out</mtext></msubsup><mo>&#x0003D;</mo><mtext>BN</mtext><mo stretchy="false">&#x00028;</mo><msub><mi>W</mi><mi>p</mi></msub><mo>&#x02217;</mo><msub><mover><mi>F</mi><mo stretchy="false">&#x007E;</mo></mover><mn>1</mn></msub><mo stretchy="false">&#x00029;</mo><mo>&#x0002C;</mo><mspace width="1em"/><msubsup><mi>F</mi><mn>2</mn><mtext>out</mtext></msubsup><mo>&#x0003D;</mo><mtext>BN</mtext><mo stretchy="false">&#x00028;</mo><msub><mi>W</mi><mi>p</mi></msub><mo>&#x02217;</mo><msub><mover><mi>F</mi><mo stretchy="false">&#x007E;</mo></mover><mn>2</mn></msub><mo stretchy="false">&#x00029;</mo></mrow></math>
BGM模块插入于ResNet18 Backbone之后、语义标记器之前（如图3.3所示）。其总参数量为1,089，仅占原始BIT总参数量（约12.0M）的0.0091%，几乎未增加计算负担。
![改进后BIT整体网络结构图](../pictures/BIT_BGM.png)
## 3.3 实验设计
### 3.3.1 输出层统一适配
各个模型在设计初衷上有所不同，原始输出层的通道数与激活方式并不统一。FC-EF与HAFF原始设计包含单通道sigmoid辅助输出，DSIFN包含四个1通道sigmoid中间层分支用于多尺度深度监督。为在同等条件下公平对比，本文将四个模型的输出层统一适配为2通道原始logits格式：通道0对应未变化类别，通道1对应变化类别，模型前向传播内部不做任何激活（Softmax或Sigmoid），将激活操作统一后移至损失函数内部处理。
具体适配如下。FC-EF将LogSoftmax层从前向传播中移除，直接输出ConvTranspose2d(16,2)的2通道logits。DSIFN将四个1通道sigmoid中间分支全部移除，仅保留最终Conv2d(16,2)分支的输出进行训练。HAFF将原先返回的四个多尺度输出缩减为解码器末端Conv2d(32,2)的单一2通道输出，LogSoftmax同样移出前向传播。BIT原生输出即为2通道logits，无需结构修改。
采用2通道输出的主要考虑如下。单通道加sigmoid方案仅输出变化概率，二值掩码需设定阈值分割，而跨模态场景下不同区域的光学和SAR对比度差异较大，合适的阈值难以统一确定。2通道加softmax方案则由模型同时输出变化与未变化两个类别的logits，两者相互约束，argmax直接给出分类结果，省去了阈值选取环节。此外，推理时取softmax后变化通道的概率值即可生成热力图，与训练阶段的输出格式保持一致。
### 3.3.2 数据预处理
数据集已按区域预切分为256×256的影像块，按训练集和测试集分别组织。各子目录内均包含A（灾前光学）、B（灾后SAR）和label（变化标签）三个文件夹。光学影像以RGB三通道读取，SAR影像为单通道灰度，复制为三通道以统一网络输入格式；标签以灰度单通道读取。训练集采用数据增强策略[21]如表3.2所示以提升模型泛化能力，测试集不做数据增强。
数据增强策略表
| 操作 | 作用 | 参数 |
|------|------|-------------|
| 图像读取 | 加载影像与标签 | 光学与SAR：RGB；标签：灰度单通道 |
| 尺寸调整 | 统一输入尺度 | 缩放至256×256像素 |
| 张量转换 | 转换为PyTorch张量 | ToTensor，像素值映射至[0,1] |
| 归一化 | 统一量纲，加速收敛 | 基于数据集各通道均值与标准差进行归一化 |
| 随机水平翻转 | 增强方向不变性 | 启用概率50% |
| 随机垂直翻转 | 增强方向不变性 | 启用概率50% |
| 随机旋转 | 增强旋转不变性 | 随机90°/180°/270° |
| 随机裁剪缩放 | 增强尺度鲁棒性 | 缩放范围[1.0,1.2]后随机裁剪|
| 随机模糊 | 增强噪声鲁棒性 | 高斯模糊，半径随机 |
| 色彩抖动 | 增强色彩不变性 | 亮度/对比度/饱和度/色调±0.3 |
数据预处理示例如图3.4所示，展示了灾前光学影像（A）、灾后SAR影像（B）及变化标签（L）经不同数据增强后的效果，包括水平翻转、旋转90°、缩放裁剪、高斯模糊与色彩抖动等操作。这些增强操作在训练过程中起到扩充样本多样性、抑制过拟合的作用：几何变换（翻转、旋转、缩放裁剪）使模型对影像拍摄角度与尺度的变化不敏感，高斯模糊迫使模型在噪声干扰下仍能提取稳定的变化特征，色彩抖动则提升模型对光照条件差异的鲁棒性，从而增强模型在未知区域的泛化能力。
![数据预处理示例](../output/diagrams/data_preprocessing.svg)
### 3.3.3 损失函数
交叉熵（Cross Entropy Loss）是分类任务中常用的损失函数，能够有效引导模型学习，通过最小化预测误差来优化模型性能。其计算公式如下：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>C</mi><mi>r</mi><mi>o</mi><mi>s</mi><mi>s</mi><mi>E</mi><mi>n</mi><mi>t</mi><mi>r</mi><mi>o</mi><mi>p</mi><mi>y</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0003D;</mo><mo>&#x02212;</mo><munderover><mo>&#x02211;</mo><mrow><mi>c</mi><mo>&#x0003D;</mo><mn>1</mn></mrow><mrow><mi>M</mi></mrow></munderover><msub><mi>y</mi><mrow><mi>o</mi><mo>&#x0002C;</mo><mi>c</mi></mrow></msub><mi>log</mi><mo stretchy="false">&#x00028;</mo><msub><mi>p</mi><mrow><mi>o</mi><mo>&#x0002C;</mo><mi>c</mi></mrow></msub><mo stretchy="false">&#x00029;</mo></mrow></math>
其中，M是类别的数量，<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>y</mi><mrow><mi>o</mi><mo>,</mo><mi>c</mi></mrow></msub></mrow></math>是真实标签的独热编码（one-hot encoding）形式，如果样本属于类别c则为1，否则为0；<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>p</mi><mrow><mi>o</mi><mo>,</mo><mi>c</mi></mrow></msub></mrow></math>是模型预测样本属于类别c的概率。当模型的预测接近真实标签时，损失会减小，从而不断提升预测的准确性。
Dice系数是一种集合相似度度量函数，取值范围为[0,1]，值越大表示集合重叠度越高，其定义如下：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>D</mi><mi>i</mi><mi>c</mi><mi>e</mi><mo stretchy="false">&#x00028;</mo><mi>A</mi><mo>&#x0002C;</mo><mi>B</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mfrac><mrow><mn>2</mn><mo>&#x02223;</mo><mi>A</mi><mo>&#x02229;</mo><mi>B</mi><mo>&#x02223;</mo></mrow><mrow><mo>&#x02223;</mo><mi>A</mi><mo>&#x02223;</mo><mo>&#x0002B;</mo><mo>&#x02223;</mo><mi>B</mi><mo>&#x02223;</mo></mrow></mfrac></mrow></math>
其中，|A∩B|表示集合A和B之间交集的元素个数，|A|和|B|分别表示集合A和B的元素个数。分子中的系数2是为了在分母中避免重复计算A和B之间的共同元素。在图像分割中，Dice损失用于衡量预测分割结果与真实标签之间的差异。设A为预测分割结果，B为真实分割标签，基于Dice系数定义对应的Dice损失：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>D</mi><mi>i</mi><mi>c</mi><mi>e</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0003D;</mo><mn>1</mn><mo>&#x02212;</mo><mi>D</mi><mi>i</mi><mi>c</mi><mi>e</mi><mo>&#x0003D;</mo><mn>1</mn><mo>&#x02212;</mo><mfrac><mrow><mn>2</mn><mo>&#x02223;</mo><mi>A</mi><mo>&#x02229;</mo><mi>B</mi><mo>&#x02223;</mo></mrow><mrow><mo>&#x02223;</mo><mi>A</mi><mo>&#x02223;</mo><mo>&#x0002B;</mo><mo>&#x02223;</mo><mi>B</mi><mo>&#x02223;</mo></mrow></mfrac></mrow></math>
Dice损失通过最小化预测分割与真实标签之间的差异，使预测结果更接近真实分布。由于Dice损失对不平衡数据集具有较好的鲁棒性，在类别不平衡的图像分割任务中尤为适用。
BCE-Dice Loss将二元交叉熵损失与Dice损失进行加权组合[22]，可在模型训练过程中同时优化分类准确率和分割精细度。总损失表示为：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0003D;</mo><mi>&#x003B1;</mi><mo>&#x000B7;</mo><mi>C</mi><mi>r</mi><mi>o</mi><mi>s</mi><mi>s</mi><mi>E</mi><mi>n</mi><mi>t</mi><mi>r</mi><mi>o</mi><mi>p</mi><mi>y</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0002B;</mo><mo stretchy="false">&#x00028;</mo><mn>1</mn><mo>&#x02212;</mo><mi>&#x003B1;</mi><mo stretchy="false">&#x00029;</mo><mo>&#x000B7;</mo><mi>D</mi><mi>i</mi><mi>c</mi><mi>e</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi></mrow></math>
对于二分类变化检测任务，交叉熵损失中的类别数M取值为2，上式等价于二元交叉熵（BCE）损失。参数α调节两项损失的相对权重，本文将其设为0.5，两项损失对总损失的贡献程度相等。
### 3.3.4 评价指标
模型性能采用混淆矩阵衍生指标进行量化评价。TP为正确检测的变化像素数，TN为正确识别的未变化像素数，FP为误检为变化的像素数，FN为漏检为未变化的像素数，各指标定义如下。
准确率（Accuracy，Acc）衡量模型预测正确的像素占总像素的比例，体现模型的整体分类能力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>A</mi><mi>c</mi><mi>c</mi><mi>u</mi><mi>r</mi><mi>a</mi><mi>c</mi><mi>y</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>T</mi><mi>N</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>T</mi><mi>N</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
精确率（Precision）衡量模型预测为变化类别的像素中实际属于该类别的比例，体现模型的误检控制能力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi></mrow></mfrac></mrow></math>
召回率（Recall）衡量模型对真实变化像素的正确检测比例，体现模型的漏检控制能力：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
F1分数（F1 Score，F1）是精确率与召回率的调和平均数，综合反映模型在精确率与召回率之间的平衡性能：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>F</mi><mn>1</mn><mtext>&#x000A0;</mtext><mi>S</mi><mi>c</mi><mi>o</mi><mi>r</mi><mi>e</mi><mo>&#x0003D;</mo><mfrac><mrow><mn>2</mn><mo>&#x000D7;</mo><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x000D7;</mo><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi></mrow><mrow><mi>P</mi><mi>r</mi><mi>e</mi><mi>c</mi><mi>i</mi><mi>s</mi><mi>i</mi><mi>o</mi><mi>n</mi><mo>&#x0002B;</mo><mi>R</mi><mi>e</mi><mi>c</mi><mi>a</mi><mi>l</mi><mi>l</mi></mrow></mfrac></mrow></math>
交并比（Intersection over Union，IoU）计算预测区域与真实区域交集与并集的比值[23]，体现分割结果与真实标签的空间匹配程度，是变化检测任务中最核心的评价指标之一：
<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>I</mi><mi>o</mi><mi>U</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>T</mi><mi>P</mi></mrow><mrow><mi>T</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>P</mi><mo>&#x0002B;</mo><mi>F</mi><mi>N</mi></mrow></mfrac></mrow></math>
在跨模态洪水变化检测任务中，洪水淹没范围通常仅占影像总面积的较小比例，存在严重的类别不平衡问题。准确率受大面积未变化像素主导，无法客观反映模型对变化区域的检测能力；精确率仅对误检敏感，召回率仅对漏检敏感，二者均无法全面反映检测质量；F1虽综合了精确率与召回率，但空间定位精度比综合平衡更为关键，IoU能更直接地衡量预测掩码与真实标注的重合程度。IoU衡量的是模型对洪水淹没范围变化区域的检测能力，关注目标区域而非大面积背景，对预测掩码与真实标签的空间重合度要求更为严格，因此本文将其作为跨模态洪水变化检测任务的主要评价指标。
### 3.3.5 训练环境与配置
模型训练基于Windows 11操作系统，使用NVIDIA RTX 4060 GPU加速，Python 3.11配合PyTorch 2.6构建训练流水线。详细的硬件与软件环境如表3.3所示。
训练环境配置表
| 类型 | 配置 | 版本 |
|------|------|------|
| 操作系统 | Windows | 11 |
| CPU | AMD R7-7735H | — |
| 内存 | DDR5 | 16GB |
| 显卡 | NVIDIA RTX 4060 | — |
| 显存 | GDDR6 | 8GB |
| Python | — | 3.11 |
| CUDA | — | 12.1 |
| PyTorch | — | 2.6 |
| Torchvision | — | 0.22 |
| NumPy | — | 2.4 |
各模型训练参考表中配置，在保证对比公平性的前提下，部分超参数根据实际训练情况合理调整，具体如表3.4所示。
训练参数配置示例表
| 参数 | 设置值 | 说明 |
|--------|--------|------|
| 输入图像尺寸 | 256×256 | 统一压缩至此分辨率 |
| 批次大小 | 24 | 每次前向传播的样本数 |
| 训练轮数 | 250 | 完整遍历训练集的次数 |
| 优化器 | AdamW| 权重衰减解耦优化器 |
| 初始学习率 | 1×10⁻³ | 控制参数更新步长 |
| 权重衰减系数 | 0.05 | L2正则化系数 |
| 学习率调度器 | CosineAnnealingWarmRestarts | 余弦退火与周期性重启 |
| 损失函数 | BCE-Dice Loss | BCE与Dice的加权组合 |
| 早停 | 20 | 早停等待轮数 |
AdamW通过将权重衰减与学习率解耦，在收敛稳定性上优于标准Adam。CosineAnnealingWarmRestarts在每个周期内按余弦函数降低学习率，周期结束时重启至初始值，帮助模型跳出局部最优解。早停机制在验证IoU连续20轮未提升时终止训练，防止过拟合。批次大小与初始学习率在训练时根据显存占用和收敛情况合理调整。
## 3.4 实验结果与分析
### 3.4.1 训练过程
从图3.5中各个模型的训练曲线可以看出，各模型在整体上均实现了训练损失与验证损失的稳步下降，验证IoU也随之持续提升并在训练后期逐渐趋于稳定。虽然BIT-BGM、FC-EF及DSIFN模型在训练过程中因CosineAnnealingWarmRestarts学习率调度策略出现了IoU突然降低与验证损失与训练损失突然上升的情况，但各模型均能迅速恢复收敛趋势，最终达到平稳状态。值得注意的是，HAFF模型凭借更强的鲁棒性训练至最大轮数250轮；而BIT-BGM、DSIFN与FC-EF模型分别约在200、130、140轮满足早停条件，同样在训练结束时保持了良好的收敛稳定性。
![模型训练曲线汇总](../output/diagrams/training_curves.svg)
### 3.4.2 性能指标与预测效果对比
各个模型在测试集（roi4和roi17）上的最终推理性能如表3.5所示。
模型性能对比表
| 模型 | Acc（%） | Precision（%） | Recall（%） | F1（%） | IoU（%） |
|------|------------|------------|------------|--------------|---------|
| BIT | 98.51 | 89.89 | 88.07 | 88.97 | 81.14 |
| BIT-BGM | 98.66 | 90.87 | 89.36 | 90.11 | 82.00 |
| FC-EF | 98.44 | 89.43 | 87.51 | 88.46 | 79.31 |
| HAFF | 98.43 | 88.67 | 88.35 | 88.51 | 79.39 |
| DSIFN | 98.37 | 89.06 | 86.88 | 87.96 | 78.51 |
从表3.5可见，四个模型在准确率上差距较小，但IoU与F1 Score呈现明显分化。BIT在全部五项指标上均取得最优，且精确率与召回率高度均衡。这种综合优势得益于Transformer的全局上下文建模能力，语义标记压缩机制使模型能在紧凑空间中整合大面积洪水区域的全局信息，有效区分山体阴影等伪变化与真实洪水区域。HAFF的精确率在四者中最低，说明其位置注意力与多视角特征滤波虽能增强变化区域响应，但在复杂地物边界处容易引入误检。FC-EF的精确率与召回率之间高度一致，U-Net的编码器-解码器结构对噪声具有天然抑制作用，误检与漏检相对均衡。DSIFN各项指标均为最低，尽管引入了深度监督与注意力机制，但其特征提取主干VGG16预训练于ImageNet自然图像数据集，与遥感影像的光谱-空间特征分布存在领域差异，限制了跨模态特征的迁移表达能力。
基于上述分析，本文选择BIT作为跨模态洪水变化检测系统的主要推理引擎。各模型性能对比如图3.6所示。
![各模型性能对比图](../output/diagrams/model_comparison.svg)
图3.7以五列对比布局展示各模型的预测结果：第一列为灾前光学影像，第二列为灾后SAR影像，第三列为真实标签，第四至七列分别为HAFF、DSIFN、FC-EF和BIT的预测结果。图中白色表示正确检测的变化像素（TP），黑色表示正确识别的未变化像素（TN），红色表示误检像素（FP），绿色表示漏检像素（FN）。
![模型预测结果可视化](../pictures/grid_comparison.svg)
从图3.7可以观察到，BIT模型的预测结果在多数样本上最接近真实标签，以下按不同场景类型分析各模型表现。
在大面积连通洪水区域（如图3.7第二行），BIT生成的变化区域边界完整、内部紧凑，无明显空洞或边缘断裂。这得益于Transformer的自注意力机制能够整合大范围上下文信息，抑制局部噪声干扰。同一场景下，FC-EF整体轮廓基本正确但内部存在少量漏检空洞；DSIFN则出现明显的边界收缩，变化区域范围偏小。在复杂地物边界场景（如图3.7第四行），BIT能够有效区分真实洪水区域与建筑阴影等伪变化，HAFF则因位置注意力缺乏对全局语义的判别能力而在此类场景下产生较多误检。
从各模型整体表现来看，FC-EF预测结果较为平滑，其U-Net的编码器-解码器结构对噪声具有天然抑制作用，但在狭窄支流等细节边界处存在过度平滑导致的漏检。HAFF对显著变化区域响应较强，但边界处呈现锯齿状伪影。DSIFN的漏检在四者中最多，边界收缩现象最为明显，与其较低的召回率一致。
# 4  跨模态洪水淹没范围变化检测系统设计与实现
## 4.1 系统需求分析与架构设计
### 4.1.1 功能性需求
本系统面向跨模态洪水淹没范围变化检测场景，需同时支撑普通用户执行检测推理与管理员开展系统运维、数据审查两类核心活动。基于用户角色划分，将主要功能性需求分为用户端功能需求与管理端功能需求两大类，如图4.1所示。
![系统功能需求用例图](../output/diagrams/use_case.svg)
由图4.1所示，系统存在“普通用户”与“系统管理员”两类核心参与者。普通用户通过用户端完成注册登录、跨模态洪水淹没范围变化检测（针对单对影像进行变化检测，以下简称为洪水检测）、批量跨模态洪水淹没范围变化检测（多对影像一次性检测，以下简称为批量洪水检测）、任务历史查询、检测结果下载及API Key管理等操作；系统管理员通过管理端完成平台数据概览、用户管理、任务管理、审查标记、标记记录管理、模型配置及管理员管理等操作。两类角色的功能集彼此独立、权限隔离，共同构成完整的业务闭环。
（a）用户端功能性需求
用户端功能性需求表
| 序号 | 角色 | 需求 | 需求依据 |
|:---:|:---|:---|:---|
| FR-U01 | 普通用户 | 用户注册与登录 | 身份标识与权限控制 |
| FR-U02 | 普通用户 | 洪水检测 | 简化人工比对流程 |
| FR-U03 | 普通用户 | 批量洪水检测 | 快速处理多组影像 |
| FR-U04 | 普通用户 | 任务历史查询 | 查阅历史检测记录 |
| FR-U05 | 普通用户 | 检测结果预览与下载 | 比对并下载检测结果 |
| FR-U06 | 普通用户 | 国际化 | 提供多语言支持 |
| FR-U07 | 普通用户 | API Key生成与调用 | 便于第三方集成 |
洪水检测为系统最核心的用户端功能，用户需上传配对的灾前光学影像与灾后SAR影像，选择检测模型后，系统调用模型服务完成推理，返回变化掩码与热力图。批量洪水检测在洪水检测基础上扩展了ZIP压缩包解析、子任务拆分、并发调度与结果打包能力。
（b）管理端功能性需求
管理端功能性需求表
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
### 4.1.2 非功能性需求
非功能性需求从系统质量属性角度约束设计与实现，本系统从以下五个维度进行规范：
（a）性能
系统所有页面的加载时间不超过3秒，列表类数据接口支持分页以避免数据量增长时响应变慢。单次推理延迟不超过2秒，批量推理（20对影像）总耗时不超过3秒。推理任务提交后，前端通过WebSocket接收实时状态推送，无需轮询即可感知任务完成。模型推理依赖GPU加速，批量洪水检测时支持多组影像一次前向传播完成推理。
（b）安全性
用户密码前端经SHA-256哈希后传输至后端，后端仅存储哈希值进行核验。系统采用JWT双体系认证，用户与管理员各自持有独立Token，Token中包含角色声明，业务层过滤器据此拦截越权请求，管理员路径拒绝普通用户Token访问。对外开放的推理接口通过API Key鉴权，与用户认证体系隔离。API Key完整值仅在创建时展示一次，列表查询返回脱敏格式。文件上传时校验格式，防止伪造扩展名攻击。
（c）可用性与可靠性
检测任务拥有明确的创建、处理中、已完成、失败四种状态，关键环节异常时任务正确迁移至失败状态并反馈原因。每个子任务独立处理，单个失败不影响同批次其他子任务。明细状态更新与主任务计数变更通过事务机制保证数据一致性。推理进度通过WebSocket实时推送，前端无需轮询即可感知任务完成。Flask模型推理服务通过模型缓存复用机制，减少重复加载开销。
（d）可维护性与可扩展性
管理员可通过管理端页面配置模型名称与推理服务地址，新增模型无需修改后端代码，系统支持动态接入。模型训练采用YAML配置文件驱动，新增实验只需编写配置文件，无需修改训练脚本。各服务模块（前端、后端、模型推理）可独立部署与更新，互不依赖。开发环境提供一键启动脚本，降低本地搭建成本。数据库表结构通过Java持久化API（JPA）自动同步，减少人工维护工作量。
（e）易用性
用户端与管理端分离为独立应用，各自针对目标用户群体设计导航与交互流程。用户端支持国际化，当前提供中英文两种语言，降低非中文用户的使用门槛。推理任务提交后通过进度条实时反馈处理进度，完成后在结果页展示变化掩码与热力图。关键操作均有即时反馈，服务异常时给出明确提示。开发环境提供一键启动脚本，降低本地部署复杂度。
### 4.1.3 系统架构设计
系统采用分层架构设计，自上而下分为表现层、业务层、模型服务层与数据层，如图4.2所示。表现层与业务层以前后端分离模式部署，通过RESTful API（以下简称API）交互；模型服务层以独立微服务形式运行，与业务层通过HTTP解耦；业务层通过Spring Data JPA（以下简称JPA）与数据层交互完成数据持久化。各层职责单一、边界清晰，严格遵循上层依赖下层、下层对上层屏蔽实现细节的分层原则。
![系统整体架构图](../output/diagrams/system_architecture.svg)
（1）表现层
表现层包含用户端与管理端两个独立应用，分别面向普通用户和系统管理员，两者共享同一业务层。表现层负责界面渲染与用户交互，通过API调用业务层获取数据并展示结果，不处理业务逻辑。
（2）业务层
业务层是系统的核心枢纽，负责处理表现层发来的请求，协调推理任务的调度与数据持久化。认证授权与权限校验在业务层统一实施，业务层作为请求调度的唯一枢纽。业务层通过HTTP调用模型服务层执行推理，并通过WebSocket向表现层推送任务状态变更。
（3）模型服务层
模型服务层负责加载预训练模型并执行推理，作为独立微服务运行。将模型推理从业务层分离，避免GPU计算阻塞业务请求，同时推理服务可独立扩展。模型服务层不直接面向用户，仅通过HTTP响应业务层的调用。
（4）数据层
数据层基于MySQL关系型数据库，负责系统数据的持久化存储与管理。业务层通过JPA与数据层交互，表现层与模型服务层不具备数据访问权限。数据层共七张核心数据表，按功能分为用户认证、业务核心与辅助管理三组。
### 4.1.4 开发环境
开发环境运行于Windows 11操作系统，基于本章的分层架构与设计，将模型服务层、业务层、数据层、用户端与管理端五个服务以独立进程部署，各服务通过本地网络地址进行通信，便于并行开发与独立调试。第3章已给出模型训练环境的硬件配置与软件版本，本节所述为系统开发环境，各服务的运行端口与技术栈如表4.3所示。
开发环境服务配置表
| 服务名称 | 运行端口 | 技术栈 |
|:---------|:--------:|:------|
| 模型服务层 | 5000 | PyTorch+Flask |
| 业务层 | 8080 | Spring Boot WebFlux |
| 数据层 | 3306 | MySQL 8.0 |
| 用户端 | 5173 | Vue 3+Vite |
| 管理端 | 5174 | Vue 3+Vite |
用户端与管理端向http://localhost:8080发送API请求，业务层通过http://localhost:5000调用模型推理接口、通过localhost:3306连接MySQL数据库。该配置确保了各层在开发阶段的逻辑隔离，同时保留了本地联调的便利性。
模型服务层的依赖管理采用uv（基于Rust构建的Python包管理器）。uv通过统一的lock文件锁定依赖版本，确保不同开发机器上可复现一致的运行环境，同时其依赖解析与安装速度远快于传统的pip方案。项目根目录下的pyproject.toml声明运行Flask推理服务所需的PyTorch、Flask等包，执行uv sync即可自动创建隔离虚拟环境并安装全部依赖。模型实验的硬件与软件环境已在第3.3.4节给出，此处不再赘述。
### 4.1.5 部署环境
由于本地GPU显存不足以支撑多用户并发推理，生产环境将模型服务层单独部署于趋动云GPU服务器（面向AI训练的云GPU平台），其余服务部署于同一台主服务器上，以docker-compose统一编排，Nginx作为反向代理网关承担SSL终结、静态资源托管与请求路由分发职责。
模型服务层运行于趋动云GPU服务器，基于uv管理依赖，以Flask开发服务器运行，对外暴露5000端口。主服务器上，业务层、MySQL数据库、客户端静态资源与Nginx由docker-compose统一编排。MySQL 8.0作为数据层独立运行，端口映射至宿主机3306，启动时自动执行数据库初始化脚本，并通过健康检查确保就绪后再启动业务层。业务层采用多阶段Docker构建：先以Maven镜像编译源码并打包为fat JAR，再将产物注入精简JRE镜像运行，监听8080端口；其容器依赖MySQL健康状态与模型服务启动状态，通过depends_on确保启动顺序。用户端与管理端分别构建为静态资源文件，由Nginx镜像统一托管，Nginx配置文件以只读卷挂载方式注入容器。
Nginx作为统一入口网关，对外暴露80与443端口，HTTP请求自动重定向至HTTPS，SSL证书由阿里云签发，挂载至Nginx容器中。Nginx依据请求路径将流量路由至对应的上游服务：用户端与管理端的静态页面、业务层的API接口。业务层通过HTTP调用趋动云上的模型服务层进行推理。前端静态资源启用gzip压缩与长期缓存策略，以降低带宽消耗并提升加载速度。部署拓扑如图4.3所示。
![生产环境部署拓扑图](../output/diagrams/deploy_topology.svg)
## 4.2 核心业务流程
### 4.2.1 跨模态洪水淹没范围变化检测
洪水检测是系统的核心业务功能，其流程如图4.4所示。用户进入检测页面后上传配对的灾前光学影像与灾后SAR影像，用户端校验文件格式与大小。用户选择模型后点击提交，用户端将影像文件通过POST请求发送至业务层。业务层创建任务记录，返回任务标识符，用户端凭此任务标识符建立WebSocket连接等待状态与结果推送。
![洪水检测流程图](../output/diagrams/single_detection_flow.svg)
任务创建后业务层异步启动推理调度：推理调度器从任务记录中取出文件路径与模型配置，通过HTTP接口将影像上传至模型服务层。模型服务层从权重目录加载预训练权重，对影像缩放至256×256像素并归一化后送入神经网络，推理完成后返回变化掩码与热力图。业务层保存结果至本地目录并更新数据库记录，任务状态迁移为已完成，通过WebSocket向用户端推送完成通知。用户端收到通知后自动展示检测结果。
### 4.2.2 批量跨模态洪水淹没范围变化检测
批量洪水检测流程与洪水检测流程共享核心推理逻辑，差异体现在输入方式和推理模式上，如图4.5所示。
![批量洪水检测流程图](../output/diagrams/batch_detection_flow.svg)
用户上传包含A/（灾前影像）和B/（灾后影像）两个子目录的ZIP压缩包，业务层解压后按文件名一一配对，为每对影像创建一条明细记录。
业务层根据模型的batch_size参数将明细记录分批，每批打包为临时ZIP发送至模型服务层。模型服务层一次性加载该批全部影像，单次前向传播处理多张影像并返回打包的结果ZIP。业务层解压结果ZIP，逐条更新明细状态。批量任务在所有明细处理完成后整体更新主任务状态，明细失败不影响同批次其他明细。进度条随完成数递增，用户端实时感知处理进度。
### 4.2.3 管理员审查标记
审查标记流程用于管理员对推理结果进行质量审查，如图4.6所示。系统支持管理员逐条复核检测结果中的变化掩码与热力图，对存在明显误检或漏检的记录添加标记，为模型优化提供人工反馈数据。
![审查标记流程图](../output/diagrams/review_mark_flow.svg)
操作时，管理员在管理端进入任务详情页，页面右侧列表展示该任务下的全部检测结果记录，每条记录附有灾前影像、灾后影像、变化掩码和热力图四张缩略图。
管理员逐条比对原始影像与检测结果，对存在明显错误的记录（如漏检洪水区域、误判山体阴影为水体等）单击标记开关，管理端调用标记接口完成操作。标记后业务层持久化该标记操作，管理端可再次点击取消标记。管理员也可在任务列表页批量勾选多个任务后执行批量标记操作。标记完成的记录可在标记管理页面汇总查看、按条件检索及打包导出。
## 4.3 表现层与业务层实现
### 4.3.1 用户端
用户端基于Vue 3组合式API与TypeScript构建，采用Vite作为构建工具，Element Plus作为UI组件库。路由由Vue Router管理，包含首页（/）、洪水检测（/edit）、批量洪水检测（/batch-edit）、任务历史（/task-history）和控制台（/console）五个页面。状态管理采用Pinia，auth模块管理用户登录态与JWT Token，用户端请求通过Axios拦截器自动附加Authorization头。国际化基于vue-i18n，语言文本通过JSON资源文件管理，当前支持中英文两种语言。用户提交检测任务后，用户端与业务层建立WebSocket连接（路径为/ws/tasks/{taskId}），监听业务层推送的任务状态变更消息并更新界面进度条。WebSocket通信基于Spring Reactive WebSocket实现，其时序逻辑如下：
（1）任务创建阶段：用户提交检测任务，用户端通过REST API发送POST请求；业务层创建任务记录（状态为PENDING），返回任务标识符作为确认。
（2）连接建立阶段：用户端获取任务标识符后，与业务层建立WebSocket连接，连接URL携带任务标识参数。
（3）状态推送阶段：连接建立后，业务层异步调用模型服务层，任务状态由PENDING迁移至PROCESSING时，业务层通过WebSocket向该用户会话推送第一条进度消息；推理过程中视情况推送中间进度更新。
（4）完成通知阶段：推理完成后，业务层更新任务状态为COMPLETED或FAILED，保存结果文件路径，通过WebSocket推送最终状态消息；用户端收到消息后，自动更新任务列表并展开结果预览区域。
（5）连接断开阶段：任务结束后，用户退出登录或页面关闭时，用户端主动关闭WebSocket连接；业务层检测到连接断开后，清理对应的会话映射，避免内存泄漏。
上述机制确保了用户端在提交任务后仅需监听WebSocket消息即可感知任务全生命周期状态，无需以轮询方式反复查询业务层。
WebSocket连接在任务完成后自动断开。
### 4.3.2 管理端
管理端与用户端共享技术栈，但作为独立应用构建和部署，拥有独立的入口文件与路由表。路由配置由导航守卫保护，未登录状态访问管理端任何页面均自动跳转至登录页。管理端包含仪表盘（/）、用户管理（/users）、任务管理（/tasks）、任务详情（/task/:id）、审核标记（/review）、标记管理（/marks）、模型管理（/models）和管理员管理（/admins）八个页面。仪表盘页面通过ECharts可视化展示用户量、任务量及任务状态分布。审核标记页面支持四图并列预览与标记操作。管理员认证信息存储于独立的Pinia store中，与用户端auth模块完全隔离。
### 4.3.3 Controller层与路由
业务层基于Spring Boot WebFlux构建，整体遵循Controller-Service-Repository三层架构。Controller层按功能模块划分路径：认证接口以/auth/为前缀，检测任务以/tasks/为前缀，管理端以/admin/为前缀。Controller层负责接收HTTP请求与参数校验，包含AuthController（用户认证）、AdminController（管理端接口）、TaskController（检测任务）、InferenceController（统一推理入口）、ModelController（模型列表）、ApiKeyController（API Key管理）和OpenApiController（对外推理接口）七个控制器。
表现层与业务层之间以REST API作为主要通信方式。所有接口采用统一的JSON封装格式：正常响应包含业务状态码、状态描述与业务数据三个字段，分页接口附加分页元数据；错误响应保持同一结构，通过状态码区分业务异常与系统异常。认证信息通过HTTP Authorization请求头以JWT Token传递。
### 4.3.4 Service层与文件存储
Service层封装业务逻辑。业务层与数据层之间通过Spring Data JPA通信，Repository接口封装SQL操作，事务由Spring声明式事务管理。其中TaskService负责任务的创建、查询与删除，InferenceService负责与模型服务层的通信，TaskSimulator负责推理任务的异步调度与状态更新，FileService负责文件存储管理。Repository层基于Spring Data JPA操作MySQL数据库，通过接口方法命名自动生成查询。
文件存储各目录的说明如表4.4所示，uploads/下的临时文件在任务完成后自动清理。
文件存储目录说明表
| 目录 | 存储内容 |
|------|---------|
| /pictures/opt/ | 光学影像 |
| /pictures/sar/ | SAR影像 |
| /pictures/result/ | 变化掩码 |
| /pictures/heatmap/ | 热力图 |
| uploads/temp/ | 批量洪水检测临时解压 |
| uploads/temp/ | 批量结果打包 |
业务层通过WebFlux静态资源配置将/pictures/下所有文件映射至本地文件系统，用户端可直接通过URL访问所有已存储的文件。上述目录构成了系统的文件存储体系，文件从上传到访问的完整数据流如图4.7所示。用户或批量上传的影像经FileService转换为WebP后分别存入光学与SAR目录，TaskSimulator读取预处理后的影像完成推理，将变化掩码与热力图写入对应结果目录，用户端通过静态资源映射从/pictures/获取所有存储文件。
![文件存储数据流图](../output/diagrams/file_storage.svg)
### 4.3.5 过滤器与全局处理器
本系统通过JJWT实现JWT的签发与验证，采用HMAC-SHA256签名算法，构建了用户和管理员两套独立的认证体系。成功登录后，业务层签发Access Token（有效期24小时）与Refresh Token（有效期7天），分别用于短周期请求鉴权与长周期免登录续期。用户注册时密码经SHA-256哈希后传输至后端，后端仅存储哈希值。Access Token载荷中包含用户标识与角色声明，用户体系声明role=user，管理员体系声明role=admin，管理员登录接口独立为/admin/login与用户登录路径/auth/login隔离。
在JWT认证之外，系统提供API Key机制以支撑程序化调用需求。用户在控制台页面可生成以sk-drawroi-为前缀的API Key，完整值仅在创建时展示一次，后续列表查询返回脱敏格式（前8位+星号+后4位）。第三方调用开放推理接口时，将API Key附加于Api-Key请求头，业务层校验Key是否存在、是否启用及是否过期。
JWT认证过滤器根据请求路径分级处理：登录注册（/auth/）、静态资源（/pictures/）及开放API（/drawRoi）等公开路径直接放行，其余路径校验Token签名与有效期，/admin/路径额外校验管理员角色。全局异常处理器统一捕获各层抛出的异常，将业务异常与系统异常转换为一致的错误响应格式。此外，TaskProgressPublisher维护任务标识与WebSocket会话的映射关系，在任务状态变更时将更新消息推送至对应用户端会话，用户端无需轮询即可感知任务完成。上述组件与主链路的调用关系如图4.8所示。
![业务层组件关系图](../output/diagrams/backend_components.png)
## 4.4 模型服务层设计
### 4.4.1 模型加载与路由
业务层与模型服务层之间采用HTTP协议通信，基于Spring WebClient实现异步非阻塞调用。当用户提交检测请求时，业务层根据所选模型从数据库中查找对应的推理服务地址，向模型服务层发起POST请求并上传影像文件。模型服务层接收请求后加载对应预训练权重，执行推理并将结果返回业务层。单次推理返回包含变化掩码与热力图的JSON结构化数据，批量推理返回记录预测结果的ZIP压缩包。整个过程基于响应式流实现异步非阻塞调用，业务线程无需等待模型推理完成即可继续处理其他请求。
模型推理服务基于PyTorch与Flask构建，作为独立微服务运行。模型权重存放于predict_weights/{model_name}/目录，每个模型对应一个子目录，包含config.yaml（模型名称、图像尺寸）和best.pt（训练保存的最优权重）。推理接口采用Flask的URL路径参数机制，路由定义为/predict/<model_name>/<mode>，根据mode区分single（单次）与batch（批量）。服务收到请求后从URL中提取模型名称，首先检查对应模型是否已加载至显存或内存；若已存在则直接复用，否则从对应目录加载配置与权重至GPU显存（GPU可用时）或CPU内存并缓存。推理完成后模型保持加载状态，供后续请求复用。
### 4.4.2 推理流程与模型缓存
推理时，服务对输入影像执行缩放至目标尺寸、归一化至[-1，1]的预处理，送入模型进行前向传播。每次推理产生两个输出：二值变化掩码和概率热力图。模型输出两通道原始logits（即神经网络最后一层的未归一化输出值，通道0为非洪水区域，通道1为洪水区域），分别经两条路径处理：对logits做argmax得到二值变化掩码，标明每个像素是否属于洪水区域；对Softmax归一化后的通道1概率图应用Jet色彩映射，洪水概率越高的区域越接近暖色（红），概率越低的区域越接近冷色（蓝），由此生成热力图。两者均以WebP格式编码返回。批量模式下，服务接收ZIP压缩包，解压后按文件名配对影像，将所有影像对一次性送入GPU前向传播，结果以ZIP包返回。模型复用机制同4.4.1节，推理完成后模型保持加载状态供后续请求复用。模型推理的完整流水线如图4.9所示。
![模型推理流水线](../output/diagrams/inference_pipeline.svg)
## 4.5 数据库设计
### 4.5.1 数据表总览
系统采用关系型数据库MySQL，基于InnoDB存储引擎保障事务一致性。数据库共设计七张核心数据表，按功能可分为三组：认证相关表（user、admin_user、api_key）、业务核心表（task、task_detail）和辅助管理表（task_detail_mark、model）。各表说明如表4.5所示。
核心数据表
| 表名 | 分组 | 说明 |
|------|:----:|------|
| user | 认证 | 用户表 |
| admin_user | 认证 | 管理员表 |
| api_key | 认证 | API Key表 |
| task | 业务 | 任务表 |
| task_detail | 业务 | 任务明细表 |
| task_detail_mark | 辅助 | 标记记录表 |
| model | 辅助 | 模型配置表 |
各表的设计遵循第三范式（3NF），消除了非主属性对候选键的传递依赖。实体间通过逻辑外键（即存储关联表主键的字段）建立引用关系，任务删除时级联清理关联的明细、标记记录及文件。认证组三张表共同支撑用户与管理员的身份认证及API密钥鉴权体系；业务组两张表构成任务从创建到完成的数据主链；辅助组两张表分别服务于审查标记与模型配置管理。
### 4.5.2 用户与管理员表
（1）用户表
用户表存储普通注册用户的基本信息，字段设计如表4.6所示。为兼容国际化用户，姓名拆分为名（first_name）和姓（last_name），name为全名。电子邮箱字段建立唯一性约束索引，在数据库层面保证用户邮箱的唯一性；密码字段仅存储SHA-256哈希值，明文密码在任何环节均不落库，避免数据库泄露导致密码泄露。
用户表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 用户标识，主键 |
| name | VARCHAR（100） | 姓名 |
| first_name | VARCHAR（50） | 名 |
| last_name | VARCHAR（50） | 姓 |
| email | VARCHAR（255） | 电子邮箱，唯一索引 |
| password_hash | VARCHAR（255） | 密码密文 |
| avatar_url | VARCHAR（500） | 头像链接 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |
（2）管理员表
管理员表存储管理员账户信息，字段设计如表4.7所示。用户表与管理员表独立设计，实现两套认证体系的物理隔离；role字段区分管理员权限等级。
管理员表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 管理员标识，主键 |
| name | VARCHAR（100） | 管理员姓名 |
| email | VARCHAR（255） | 电子邮箱，唯一索引 |
| password_hash | VARCHAR（255） | 密码密文 |
| avatar_url | VARCHAR（500） | 头像链接 |
| role | INT | 权限等级 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |
### 4.5.3 任务表、任务明细表与标记记录表
（1）任务表
任务表记录检测任务的基本信息，字段设计如表4.8所示。task_type区分洪水检测与批量洪水检测两种模式；status标记任务从待处理、处理中到完成或失败的状态流转；total_count与processed_count配合实现进度追踪。
任务表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 任务标识，主键 |
| user_id | BIGINT | 用户标识 |
| model_id | BIGINT | 模型标识 |
| name | VARCHAR（255） | 任务名称 |
| task_type | VARCHAR（20） | 任务类型 |
| total_count | INT | 总处理数 |
| processed_count | INT | 已完成数 |
| status | INT | 执行状态 |
| created_at | DATETIME | 创建时间 |
| completed_at | DATETIME | 完成时间 |
（2）任务明细表
任务明细表记录每个任务的详细信息和推理结果，字段设计如表4.9所示。opt_image_url与sar_image_url分别存储输入的光学与SAR影像路径；result_url与result_heatmap_url存储推理产出；error_message记录任务失败原因，便于排查。
任务明细表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 明细标识，主键 |
| task_id | BIGINT | 任务标识 |
| name | VARCHAR（255） | 名称 |
| opt_image_url | VARCHAR（500） | 光学影像路径 |
| sar_image_url | VARCHAR（500） | SAR影像路径 |
| result_url | VARCHAR（500） | 变化掩码路径 |
| result_heatmap_url | VARCHAR（500） | 热力图路径 |
| status | INT | 状态 |
| error_message | VARCHAR（1000） | 错误信息 |
| created_at | DATETIME | 创建时间 |
| completed_at | DATETIME | 完成时间 |
（3）标记记录表
标记记录表记录管理员的审查标记信息，字段设计如表4.10所示。
标记记录表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 标记标识，主键 |
| task_detail_id | BIGINT | 任务明细标识 |
| task_id | BIGINT | 任务标识 |
| marked_by | BIGINT | 管理员标识 |
| remark | VARCHAR（500） | 备注 |
| created_at | DATETIME | 创建时间 |
### 4.5.4 模型配置表
模型配置表记录系统支持的AI模型配置，字段设计如表4.11所示。启用状态字段控制模型是否对用户可见；服务地址字段实现模型与部署地址的解耦，便于运维管理。
模型配置表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 模型标识，主键 |
| name | VARCHAR（50） | 模型名称，唯一索引 |
| description | VARCHAR（255） | 描述 |
| endpoint_url | VARCHAR（500） | 服务地址 |
| status | INT | 启用状态 |
| batch_size | INT | 批处理大小 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |
### 4.5.5 API Key表
API Key表记录用户的API密钥信息，字段设计如表4.12所示。密钥值格式为sk-drawroi-前缀加32位随机字符串，创建时返回完整密钥，后续查询仅展示掩码值。校验时检查启用状态，每次校验通过后更新最后使用时间。
API Key表结构
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | BIGINT | 密钥标识，主键 |
| user_id | BIGINT | 所属用户标识 |
| key_value | VARCHAR（64） | 密钥值，唯一索引 |
| name | VARCHAR（100） | 密钥名称 |
| status | INT | 启用状态 |
| created_at | DATETIME | 创建时间 |
| last_used_at | DATETIME | 最后使用时间 |
### 4.5.6 表关系说明
系统采用关系型数据库MySQL，基于InnoDB存储引擎保障事务一致性和行级锁并发能力。数据库共设计七张核心数据表，按功能可分为三组：认证相关表（user、admin_user、api_key）、业务核心表（task、task_detail）和辅助管理表，其关系如图4.10所示。
![数据库ER图](../output/diagrams/er_diagram.svg)
# 5  跨模态洪水淹没范围变化检测系统测试
## 5.1 功能性测试
### 5.1.1 用户端测试
依据第4.1.1节定义的用户端功能性需求，用户注册与登录（FR-U01）的测试用例见表5.1，洪水检测（FR-U02）及结果预览下载（FR-U05）见表5.2，批量洪水检测（FR-U03）见表5.3，任务历史查询（FR-U04）见表5.4。国际化（FR-U06）与API Key管理（FR-U07）的测试在非功能性测试的兼容性与安全性测试中覆盖。
用户注册与登录模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-01 | 用户注册—正常流程 | 提交有效邮箱、密码与昵称的注册请求 | 注册成功，跳转至登录页面 | 符合预期 |
| TC-02 | 用户注册—邮箱格式校验 | 提交不符合邮箱格式规范的注册请求 | 前端拦截并提示格式错误，阻止请求提交 | 符合预期 |
| TC-03 | 用户注册—重复注册拦截 | 使用已注册邮箱再次提交注册请求 | 后端返回邮箱已存在状态码，前端弹窗提示 | 符合预期 |
| TC-04 | 用户登录—Token签发 | 使用正确邮箱与密码提交登录请求 | 后端签发JWT Token，前端完成本地存储 | 符合预期 |
| TC-05 | 用户登录—Token过期处理 | 使用过期Token访问受保护接口 | 后端返回401未授权状态码，前端自动跳转登录页 | 符合预期 |
洪水检测模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-06 | 影像上传—格式校验 | 分别上传JPG、PNG、TIF、WebP格式影像文件 | 四种格式均通过校验，进入模型选择阶段 | 符合预期 |
| TC-07 | 影像上传—大小限制 | 上传超出大小阈值的影像文件 | 前端提示文件大小超限，阻止上传 | 符合预期 |
| TC-08 | 模型选择与切换 | 依次选择四种集成模型提交检测请求 | 系统正确选择模型并返回检测结果 | 符合预期 |
| TC-09 | 推理进度与结果展示 | 上传有效影像并提交检测请求 | WebSocket推送进度更新，完成后四图并列展示 | 符合预期 |
| TC-10 | 结果下载 | 触发掩码图与热力图的下载请求 | 浏览器触发下载，文件内容符合要求 | 符合预期 |
批量洪水变化检测模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-11 | ZIP格式校验 | 上传非ZIP后缀的压缩包文件 | 前端提示仅支持ZIP格式，阻止上传 | 符合预期 |
| TC-12 | 目录结构校验 | 上传缺失A/B子目录结构的ZIP包 | 前端解压校验失败，返回目录结构不符合规范提示 | 符合预期 |
| TC-13 | 批量推理与进度推送 | 上传包含20对影像的ZIP压缩包 | 约2.5秒内完成全部推理 | 符合预期 |
| TC-14 | 结果打包下载 | 批量任务完成后触发打包下载请求 | 前端ZIP打包成功，文件数量与任务数一致 | 符合预期 |
任务历史模块功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-15 | 分页查询 | 任务总量1000条，选择每页12条，请求第5页 | 正确返回第49–60条记录，响应时间≤200ms | 符合预期 |
| TC-16 | 任务类型筛选 | 切换选项卡至单次任务 | 仅展示单次任务类型的任务 | 符合预期 |
| TC-17 | 结果回显与再下载 | 触发历史任务详情查看请求 | 正确加载四图预览，支持结果文件再次下载 | 符合预期 |
### 5.1.2 管理端测试
依据第4.1.1节定义的管理端功能性需求，平台数据概览（FR-A02）、用户管理（FR-A03）、检测结果审核（FR-A05）、标记记录管理（FR-A06）及模型管理（FR-A07）的测试用例见表5.5。管理员登录（FR-A01）、任务管理（FR-A04）与管理员管理（FR-A08）的验证分别在安全性测试及管理端各功能模块的集成测试中完成。
管理端功能测试用例
| 用例编号 | 测试项 | 操作步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| TC-18 | 数据概览统计 | 管理员身份登录后进入仪表盘页面 | 正确展示统计图表 | 符合预期 |
| TC-19 | 用户列表查询 | 搜索用户邮箱关键字 | 表格实时过滤，仅匹配关键字 | 符合预期 |
| TC-20 | 审查标记 | 进入任务详情页提交标记错误 | 任务标记状态置为已标记 | 符合预期 |
| TC-21 | 标记记录导出 | 勾选3条标记记录后点击批量导出 | 生成包含原始数据的ZIP压缩包 | 符合预期 |
| TC-22 | 模型启禁用 | 将BIT设为禁用状态 | 用户端模型列表不再显示BIT | 符合预期 |
综合上述测试结果，用户端7项需求（FR-U01至FR-U07）与管理端8项需求（FR-A01至FR-A08）的全部功能测试均通过，系统功能正确性与交互完整性得到验证。
## 5.2 非功能性测试
### 5.2.1 性能测试
性能测试关注推理延迟与WebSocket推送实时性，测试结果如表5.6所示。各项测试重复10次取均值作为最终结果。推理延迟测试通过用户端的API Key接口直接调用模型服务，绕过前端与WebSocket层，测量从请求提交到结果返回的耗时：256×256输入的单次洪水检测平均耗时约1.2秒，批量洪水检测（20对影像）总耗时约2.5秒。WebSocket推送延迟从任务创建完成到任务完成的端到端耗时与单次推理时间基本一致，平均约1.2秒。
性能测试用例
| 测试编号 | 测试项 | 测试条件与步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| Perf-01 | 单次推理延迟 | 上传256×256影像对，记录提交至结果返回时间 | 平均延迟≤2秒 | 平均约1.2秒，符合预期 |
| Perf-02 | 批量洪水检测吞吐 | 上传20对影像的ZIP压缩包 | 总耗时≤3秒 | 约2.5秒，符合预期 |
| Perf-03 | WebSocket推送延迟 | 记录任务创建成功到任务完成的时间 | 延迟与单次推理时间相近 | 平均约1.2秒，符合预期 |
### 5.2.2 安全性测试
安全测试重点验证认证授权机制与输入防御能力，测试结果如表5.7所示。文件上传方面，前端对图片格式（仅允许JPG、PNG、TIF、WebP）及大小（不超过20MB）进行校验，不合法文件在上传阶段即被拦截。JWT双体系认证方面，用户Token访问管理员路径返回403，管理员Token不受影响；签名被篡改或过期的Token在后端过滤器层被拒绝。API Key鉴权方面，对外推理接口/drawRoi仅依据Api-Key请求头鉴权，不合法或已删除的Key无法通过校验。密码存储方面，密码在前端经SHA-256哈希后传输至后端，后端仅存储哈希值，明文密码不在任何日志或响应中出现。
安全性测试用例
| 测试编号 | 测试项 | 测试条件与步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| Sec-01 | JWT角色隔离 | 使用用户Token访问/admin/路径 | 返回403禁止访问 | 符合预期 |
| Sec-02 | JWT签名校验 | 提交被篡改签名的Token | 返回401未授权 | 符合预期 |
| Sec-03 | JWT过期处理 | 使用已过期的Token访问受保护接口 | 返回401，前端自动跳转登录 | 符合预期 |
| Sec-04 | API Key隔离 | 使用合法API Key访问/drawRoi | 正常完成推理并返回结果 | 符合预期 |
| Sec-05 | API Key删除 | 使用已删除的API Key访问接口 | 返回401禁止访问 | 符合预期 |
| Sec-06 | 批量洪水检测ZIP格式校验 | 上传非ZIP格式压缩包 | 前端拦截并提示格式错误 | 符合预期 |
| Sec-07 | 密码哈希存储 | 注册后查询数据库密码字段 | 字段存储为SHA-256哈希值 | 符合预期 |
### 5.2.3 兼容性与易用性测试
本项验证系统在不同运行环境下的表现及用户交互的友好程度，测试结果如表5.8所示。浏览器兼容性方面，系统在Chrome120+、Edge120+两款主流浏览器上均正常显示，所有交互功能可用。国际化方面，中英文切换响应即时、无布局错位，所有页面文案均正确加载对应语言资源。异常场景反馈方面，网络中断、服务超时等异常情况下前端均给出明确提示而非白屏，推理失败的任务正确迁移至FAILED状态并在前端显示错误原因。
兼容性与易用性测试用例
| 测试编号 | 测试项 | 测试条件与步骤 | 预期结果 | 实际结果 |
|:--------:|:------|:---------|:---------|:---------|
| Comp-01 | Chrome浏览器 | 在Chrome120+中打开系统全部页面 | 布局正常，功能可用 | 符合预期 |
| Comp-02 | Edge浏览器 | 在Edge120+中打开系统全部页面 | 布局正常，功能可用 | 符合预期 |
| Comp-03 | 中英文切换 | 分别在中文和英文界面执行核心操作流程 | 所有文案正确切换，无截断或重叠 | 符合预期 |
| Comp-04 | 错误提示反馈 | 模拟网络中断后提交检测请求 | 前端给出明确网络异常提示 | 符合预期 |
| Comp-05 | 任务失败反馈 | 向推理服务发送格式错误的影像数据 | 任务标记为FAILED | 符合预期 |
## 5.3 测试总结
综合功能性测试与非功能性测试的结果，系统在第4章定义的全部需求上均达到了设计要求。
功能需求方面，用户端7项需求（FR-U01至FR-U07）的17条测试用例（TC-01至TC-17）和管理端8项需求（FR-A01至FR-A08）的5条测试用例（TC-18至TC-22）全部通过，覆盖了从注册登录、影像上传、模型推理、结果下载到管理员审查标记与模型管理的完整业务链路，功能正确性与交互完整性得到验证。
非功能需求方面，单次洪水检测延迟约1.2秒，批量洪水检测（20对影像）约2.5秒，WebSocket推送端到端耗时与推理时间一致，达到预期的性能指标；JWT双体系认证、API Key隔离鉴权、前端文件格式校验及密码前端SHA-256哈希传输均通过测试，满足安全要求；两款主流浏览器正常适配，中英文切换即时响应，异常场景均提供明确反馈。
综上，基于BIT的跨模态洪水淹没范围变化检测系统在功能完整性、推理性能、安全性及兼容性方面均通过测试验证。
# 6  总结与展望
## 6.1 总结
本文针对跨模态洪水淹没范围变化检测系统的设计与实现问题，完成了模型实验与结果分析、系统架构设计与平台实现三方面工作，主要工作如下：
（1）模型实验与结果分析
在CAU‑FLOOD数据集（18个研究区域，共18302张256×256切片）上，对FC‑EF、DSIFN、HAFF和BIT‑BGM四种网络进行统一训练与对比评估。实验结果表明，BIT‑BGM通过在原版BIT的Backbone与语义标记器之间引入双时相门控模块（BGM），实现了通道级双向软调制对齐。相较于原版BIT，该方法仅增加1089个参数，IoU便由81.14提升至82.00，性能全面领先其余对比方法，因此被选为系统主要推理引擎。
（2）系统架构设计
采用前后端分离的四层微服务架构。表现层由Vue 3+TypeScript双前端应用构成，分别面向普通用户与系统管理员；业务层基于Spring Boot WebFlux响应式框架构建，实现了JWT双体系认证授权、WebSocket实时状态推送和WebClient异步模型调用等核心能力；模型服务层以PyTorch+Flask构建独立推理服务，与业务层解耦。各层之间通过REST API、WebSocket与HTTP通信，形成了职责清晰、松耦合的系统架构。
（3）平台实现
系统定义了用户端七项、管理端八项功能性需求，围绕七张核心数据表构建了数据库模型，支撑了洪水检测、批量洪水检测与审查标记三个核心业务流程。用户无需深度学习背景，通过Web界面即可完成检测操作，单次洪水检测平均耗时约1.2秒，批量洪水检测20对影像约2.5秒，WebSocket实时推送使任务状态即时可见，降低了遥感影像分析的使用门槛。模型服务层部署于趋动云GPU服务器，其余服务以Docker容器化方案部署，经功能与非功能测试验证，系统在功能完整性、推理性能与安全性方面均达到设计要求，具备面向实际洪水监测场景的服务能力。
## 6.2 展望
当前系统在输入尺度、数据来源、标注方式及应用场景等方面仍存在不足。针对上述局限，以下从模型、数据、系统功能与应用拓展四个方向提出改进思路：
（1）支持任意尺寸输入、轻量化与半监督/自监督训练
当前系统固定输入尺寸为256×256，高分辨率原始遥感影像需预先降采样，细节信息存在损失风险。在任意尺寸输入方面，可借鉴滑动窗口策略将高分辨率影像切分为固定尺寸的窗口分别推理，再拼接还原为完整结果。窗口之间可采用非重叠方式以保证计算效率，或采用重叠方式配合边界融合方法消除拼接伪影，常见的边界融合方法包括加权平均、高斯融合与羽化等，从而支持任意尺寸影像的直接推理。
在模型轻量化方面，针对BIT模型Transformer模块计算复杂度较高的问题，可探索基于知识蒸馏的师生网络压缩方案（以原始BIT为教师网络，训练轻量化的学生网络），或采用INT8/FP16模型量化技术，在精度损失可控的前提下降低推理延迟。
洪水变化检测的像素级标注成本较高，大规模标注数据难以持续获取。半监督学习（如FixMatch、Mean Teacher）可利用少量标注样本与大量未标注数据联合训练，充分挖掘未标注影像中的特征分布信息。自监督预训练（如MAE）则通过在大规模无标注遥感影像上进行掩码重建预训练，使模型习得通用的地物表征能力，再在少量标注样本上微调，从而在标注稀缺的场景下仍能保持较高的检测精度。
（2）引入多源数据集
CAU-FLOOD数据集虽覆盖多个国家和地区，但样本量与场景多样性仍有局限。可引入Sen1Floods11（Sentinel-1/2配对数据，覆盖全球11个洪水事件）、WorldFloods（Sentinel-2光学数据，全球多地区洪水标注）及GFIM（Google Flood Inundation Mapping）等公开数据集，通过多数据集联合训练提升模型在不同地理区域与洪水类型上的泛化能力。
（3）构建增量微调闭环
当前管理员审查标记的结果已可通过导出功能供离线分析使用，但从标记数据的收集、筛选到模型再训练仍依赖人工操作，尚未形成端到端的自动化迭代闭环。基于增量学习的研究基础，可设计定期增量微调流程：按月或按季度从标记记录表中提取新增错误标记样本，与原始训练数据混合构成增量训练集，采用较低学习率对预训练BIT模型进行有限轮数的微调，以实现模型的持续进化。此外，大语言模型（Large Language Model）辅助标注功能可通过定制化的提示策略为管理员提供智能预标注建议，降低人工审查的认知负担。
（4）对接实时卫星数据流与GIS平台
当前系统主要面向离线批量洪水检测场景，检测时效性受限于用户手动上传数据。洪水事件发生后，系统可通过Copernicus Data Space Ecosystem及Google Earth Engine等开放接口自动获取对应区域的灾后SAR影像与灾前光学影像，触发变化检测流程。检测结果以GeoTIFF或Shapefile格式输出后，可叠加至地理信息系统（GIS）平台进行空间分析（如淹没面积统计、受影响人口估算），为应急管理部门提供可量化的决策支持数据。