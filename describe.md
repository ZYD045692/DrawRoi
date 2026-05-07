# DrawROI 系统概述

DrawROI 是一个面向遥感影像智能解译的**变化检测全栈平台**，支持光学（OPT）与合成孔径雷达（SAR）双时相影像的协同变化检测。系统覆盖从算法研发、工程部署到学术产出的完整闭环。

---

## 架构设计

系统采用**前后端分离 + 模型微服务独立部署**的三层架构：

```
用户前端 (Vue 3)    管理前端 (Vue 3)
       │                    │
       └────────┬───────────┘
                │ REST + WebSocket
        ┌───────▼────────┐
        │  Spring Boot   │  ← JWT 认证（user/admin 双体系）
        │  WebFlux 后端  │  ← WebClient 异步调用模型
        │  Java 21 + JPA │  ← MySQL 8.0
        └───────┬────────┘
                │ HTTP
        ┌───────▼────────┐
        │  PyTorch +     │  ← 4 种变化检测网络
        │  Flask 推理服务 │  ← 单图 / 批量推理
        └────────────────┘
```

- **Nginx** 作为生产环境统一网关，负责反向代理、SSL 终结与静态资源缓存
- **WebSocket** 实现推理任务状态的实时推送
- **双前端用户体系**：普通用户与管理员各自独立认证，独立前端入口

---

## 模块详解

### 1. 用户前端 — `renderer/`

基于 **Vue 3 Composition API + TypeScript + Vite 7** 构建的单页应用，使用 Element Plus 组件库与 Pinia 状态管理，通过 Axios 与后端通信。

**页面路由：**

| 路径 | 页面 | 核心功能 |
|------|------|---------|
| `/` | 首页 | 项目介绍、快速入口 |
| `/edit` | 单图检测 | 上传 OPT+SAR → 选择模型 → 数据处理 → 推理 → 结果预览（掩码+热力图）→ 下载 |
| `/batch-edit` | 批量检测 | 上传 ZIP（含 A/B 目录）→ 选择模型 → 数据处理 → 批量推理 → 结果预览（掩码+热力图） → 下载|
| `/task-history` | 任务历史 | 分页历史记录、状态轮询、结果下载 |
| `/api` | API 文档 | 在线查看后端接口文档 |

**特色：**
- 集成 **vue-i18n** 实现中英文切换
- 内置 **JSZip** 支持打包下载（批量结果 + 标记结果）
- 任务状态自动轮询，实时展示推理进度

### 2. 管理前端 — `rendererAdmin/`

独立的管理员控制台，结构与用户前端相同（Vue 3 + Element Plus + Pinia）。

**页面路由：**

| 路径 | 页面 | 核心功能 |
|------|------|---------|
| `/login` | 登录 | 管理员独立认证 |
| `/` | 数据概览 | 总用户/任务数、状态分布统计 |
| `/users` | 用户管理 | 用户列表搜索、查看任务数 |
| `/tasks` | 任务管理 | 全平台任务列表、搜索/详情/下载/删除 |
| `/task/:id` | 任务详情 | 四图预览（OPT/SAR/结果/热力图） |
| `/review` | 审查页面 | 标记明显错误的推理结果 |
| `/marks` | 标记管理 | 集中管理标记记录、缩略图预览、批量下载 |
| `/models` | 模型管理 | AI 模型增删改查、启用/禁用、推理地址配置 |

### 3. 后端 — `backend/drawroi/`

**Spring Boot 4.0.3 WebFlux** 响应式后端（Java 21），采用 Reactor 异步非阻塞模型处理高并发，Spring Data JPA 完成 MySQL ORM 映射。

**核心依赖：**
- `spring-boot-starter-webflux` — 响应式 Web 框架
- `spring-boot-starter-data-jpa` — ORM + MySQL 8.0
- `jjwt 0.12.6` — JWT 无状态认证（用户/管理员双体系）
- `springdoc-openapi-webflux-ui 3.0.2` — 自动生成 API 文档
- `commons-io 2.16.1` — 文件操作
- `spring-security-crypto` — 密码加密

**认证机制：**
- 用户 token 携带 `role=user`，管理员 token 携带 `role=admin`
- 旧 token 无 role 字段时默认视为 user
- `/admin/*` 路由仅允许 admin 角色访问
- JWT 密钥、过期时间通过 `application.yml` 配置

**关键业务流程（单图检测）：**
1. 用户上传 OPT + SAR 图片 → `TaskController`
2. 后端保存图片到 `uploads/`，创建 Task + TaskDetail 记录
3. `InferenceService` 通过 `WebClient` 异步调用 Flask 模型服务
4. 模型返回掩码 + 热力图 → 后端保存结果文件 → 更新任务状态
5. WebSocket 实时推送进度 → 前端展示结果

**API 设计：**
- 统一响应格式：`{ code, message, data }`
- 分页接口统一返回：`{ records, total, page, pageSize }`
- 全局异常处理，统一错误响应

### 4. 模型服务 — `model/`

独立部署的 **PyTorch + Flask** 推理微服务，与业务后端完全解耦。

**支持的 4 种变化检测网络：**

| 模型 | 特点 |
|------|------|
| **BIT** | Vision Transformer 结合 CNN，全局上下文建模 |
| **DSIFN** | 交互式特征融合网络 |
| **FC-EF** | 经典全卷积孪生网络 |
| **HAFF** | 分层注意力特征融合 |

**推理流程：**
1. 接收成对 OPT/SAR 影像（单图或 ZIP 批量）
2. 图像标准化预处理：Resize(256×256) → ToTensor → Normalize(0.5, 0.5)
3. 模型前向推理 → 输出变化概率图
4. 后处理：阈值分割 → 二值掩码 + Jet 热力图
5. 返回 base64（单图）或 ZIP 包（批量）

**训练系统：**
- YAML 配置文件驱动（`train_config/*.yaml`）
- 支持的优化器：AdamW / Adam / SGD / RAdam
- 支持的调度器：CosineAnnealing / CosineWarmRestarts / StepLR / ReduceLROnPlateau / Poly
- 早停机制、TensorBoard 可视化
- 自动版本管理：`weights/model_1/` → `model_2/` → ...
- `workflow.py` 支持多模型批量对比实验
- 损失函数：`Bce_DiceLoss`（BCE + Dice 联合损失）

### 5. 论文工具 — `paper/`

Markdown 转 Word 说明书工具链，使用 python-docx + PyMuPDF + matplotlib。
支持从结构化 Markdown 源文件生成排好版的毕业设计 Word 文档。

---

## 部署方式

### 开发环境（Windows）

`start-all.bat` 一键启动四个服务：

| 服务 | 端口 | 启动方式 |
|------|------|---------|
| 模型服务 | :5000 | `.venv\Scripts\python.exe api.py` |
| 后端 | :8080 | `mvnw.cmd spring-boot:run` |
| 用户前端 | :5173 | `npm run dev` |
| 管理前端 | :5174 | `npm run dev` |

### 生产环境（Linux + Nginx）

- 前端构建产物部署到 Nginx 静态目录
- 后端打包为 fat JAR：`mvnw clean package` → `java -jar`
- 模型服务通过 systemd / supervisor 管理
- Nginx 统一暴露 443 端口（SSL），路由到各上游服务

---

## 数据库设计

| 表 | 关键字段 | 用途 |
|----|---------|------|
| `user` | id, email, password, nickname, avatar_url | 普通用户 |
| `admin_user` | id, email, password | 管理员（独立表） |
| `task` | id, user_id, task_name, task_type, status, progress | 检测任务 |
| `task_detail` | id, task_id, opt_url, sar_url, result_url, heatmap_url, is_marked | 任务明细 |
| `model` | id, name, display_name, enabled, base_url | 模型配置 |
| `api_key` | id, user_id, key, description, enabled | API Key |

---

## 项目定位

面向遥感变化检测研究者的**一站式实验平台**，提供从"数据标注 → 模型训练 → 推理部署 → 结果审查"的完整工具链。适合毕业设计、科研实验和小规模遥感应用验证。
