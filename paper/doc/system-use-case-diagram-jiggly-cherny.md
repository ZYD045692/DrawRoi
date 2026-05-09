# Batch: Redraw 9 Thesis Diagrams

## Context
论文中 `system_architecture.svg` 质量达标，作为参考标杆。其余9张图需要重画，达到同等质量标准：框不乱、布局合理、无文字越界、描述清晰、图注准确、颜色合理利用。

## 参考标杆: system_architecture.svg 的设计特征
- 白色背景 #ffffff
- 分层区域用浅色填充+虚线边框（蓝 #f0f5ff、紫 #f9f0ff、绿 #f6ffed、橙 #fff7e6）
- 节点用白色填充+对应层的彩色边框
- 连线按语义着色（REST=洋红、WebSocket=灰、JDBC=绿、HTTP=橙）
- 连线标签带背景rect，文字颜色与连线一致
- 图例框解释所有连线类型
- 文字大小一致：标题15px bold、标签12-13px
- 无重叠、无越界、间距合理

## 9 Work Units

| # | 文件 | 图号 | 类型 | 主要修改 |
|---|------|------|------|---------|
| 1 | use_case.svg | 图3.1 | 用例图 | 统一marker ID，优化连线布局 |
| 2 | file_storage.svg | 图4.1 | 数据流 | 英→中，修"PNG(.webp)"错误，统一背景 |
| 3 | backend_components.svg | 图4.2 | 组件图 | 英→中，统一背景和marker |
| 4 | inference_pipeline.svg | 图4.3 | 推理流水线 | 英→中，统一背景和marker |
| 5 | er_diagram.svg | 图4.4 | ER图 | 删未用marker，统一字体大小 |
| 6 | single_detection_flow.svg | 图4.5 | 单次检测流程 | 统一背景色，微调间距 |
| 7 | batch_detection_flow.svg | 图4.6 | 批量检测流程 | 统一背景色，优化双向箭头 |
| 8 | review_mark_flow.svg | 图4.7 | 审查标记流程 | 统一背景色，决策菱形用独立色 |
| 9 | deploy_topology.svg | 图6.1 | 部署拓扑 | 统一背景色 |

## 统一风格规范

### 基础样式
- 背景: `#ffffff` 白色
- 节点: 白色填充 + 彩色边框(stroke-width 1.5, rx 8)
- 字体: `"Helvetica Neue", Helvetica, Arial, "PingFang SC", "Microsoft YaHei", sans-serif`
- 文字大小: 标题15px bold、层名14px bold、标签12-13px

### 语义配色体系
按功能语义分配颜色，各图中相同语义用相同颜色：

| 语义角色 | 填充/背景 | 边框/连线 | 适用场景 |
|---------|----------|----------|---------|
| 用户/前端 | `#f0f5ff` 蓝底 | `#adc6ff` / `#2f54eb` | 表现层、用户端、前端组件 |
| 业务/后端 | `#f9f0ff` 紫底 | `#d3adf7` / `#722ed1` | 业务层、Service、Controller |
| 数据/存储 | `#f6ffed` 绿底 | `#b7eb8f` / `#389e0d` | 数据库、文件存储、数据层 |
| 模型/推理 | `#fff7e6` 橙底 | `#ffd591` / `#d46b08` | 模型服务、GPU、推理层 |
| 管理员/管理端 | `#e8e6e3` 灰底 | `#d0ccc7` / `#5a5a5a` | 管理员角色、管理功能 |

### 连线语义着色
| 连线类型 | 颜色 | 用途 |
|---------|------|------|
| REST API | `#c02660` 洋红 | HTTP请求 |
| WebSocket | `#4b5563` 灰 | 实时推送 |
| 数据访问 | `#15803d` 绿 | JDBC/JPA |
| 模型调用 | `#c2410c` 橙 | HTTP推理调用 |
| 通用/流程 | `#5a5a5a` 深灰 | 流程步骤、默认 |

### Marker定义（统一命名）
```xml
<marker id="a-rest" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
  <polygon points="0 0,10 3.5,0 7" fill="#c02660"/>
</marker>
<marker id="a-ws" ... fill="#4b5563"/>
<marker id="a-data" ... fill="#15803d"/>
<marker id="a-http" ... fill="#c2410c"/>
<marker id="a-default" ... fill="#5a5a5a"/>
```

### 各图配色分配

**1. use_case.svg（用例图）**
- 系统边界: 虚线 `#4a4a4a`
- 普通用户: 蓝底 `#f0f5ff` / 蓝边 `#adc6ff`
- 系统管理员: 灰底 `#e8e6e3` / 灰边 `#d0ccc7`
- 用例椭圆: 按所属层着色（认证=灰、核心=绿、数据=蓝、管理=橙）

**2. file_storage.svg（数据流）**
- 用户操作: 蓝色系
- FileService/WebFlux: 紫色系
- 存储目录(opt/sar/result/heatmap): 绿色系
- 模型推理: 橙色系

**3. backend_components.svg（组件图）**
- Controller层: 蓝色系
- Service层: 紫色系
- Repository层: 绿色系
- 外部服务(MySQL/Model): 灰色/橙色

**4. inference_pipeline.svg（推理流水线）**
- 输入影像: 蓝色系
- 预处理/Logits: 紫色系
- PyTorch模型: 橙色系
- 输出(掩码/热力图): 绿色系

**5. er_diagram.svg（ER图）**
- 认证表(user/admin/api_key): 蓝色系
- 业务表(task/task_detail): 紫色系
- 辅助表(model/mark): 绿色系

**6-8. 流程图（single/batch/review）**
- 用户端泳道: 蓝色系
- 业务层泳道: 紫色系
- 模型服务层泳道: 橙色系
- 管理端: 灰色系

**9. deploy_topology.svg（部署拓扑）**
- 用户浏览器: 蓝色系
- 主服务器容器: 紫色系
- GPU服务器: 橙色系
- 数据库: 绿色系

## 连线布局原则（关键）
- **整体规划**：先确定所有节点位置，再规划连线路径，避免逐条添加导致后期交叉
- **正交路由**：优先使用水平/垂直连线（L形折线），减少斜线
- **分层走线**：同一层的连线走同一水平通道，跨层连线走垂直通道
- **避免交叉**：调整节点顺序或位置来消除交叉，而非用跳线
- **间距留白**：连线之间保持至少10px间距，避免视觉拥挤
- **标签定位**：连线标签放在线段中点附近，不与其他元素重叠

## E2E Verification
1. `python paper/tmp/gen_<name>.py` 生成SVG
2. 确认SVG文件生成到 `paper/output/diagrams/`
3. 检查：无文字越界、连线不穿过节点、连线无交叉、标签清晰可读
