# DrawROI

> 遥感影像变化检测全栈平台 — 支持光学（OPT）与合成孔径雷达（SAR）双时相影像的 AI 协同变化检测。

DrawROI 是一个面向遥感影像智能解译的变化检测全栈平台。系统覆盖从算法研发、工程部署到学术产出的完整闭环，提供单图检测、批量 ZIP 检测、多模型并行推理、结果人工标记审查等完整业务流程。

---

## 系统架构

```mermaid
flowchart TB
    mysql[("MySQL 8.0<br/>:3306")]
    user["用户前端 Vue 3<br/>renderer/ :5173"]
    admin["管理前端 Vue 3<br/>rendererAdmin/ :5174"]
    backend["后端 Spring Boot WebFlux<br/>backend/ :8080"]
    model["模型推理服务 Flask + PyTorch<br/>model/api.py :5000"]

    mysql -->|JDBC| backend
    user <-->|REST + WebSocket| backend
    admin <-->|REST| backend
    backend -->|HTTP multipart| model
```

**分层架构**：前后端分离 + 模型微服务独立部署的三层架构。

| 层 | 组件 | 端口 | 技术 |
|----|------|------|------|
| 展示层 | 用户前端 | 5173 | Vue 3 + Vite + Element Plus |
| 展示层 | 管理前端 | 5174 | Vue 3 + ECharts |
| 业务层 | 后端 API | 8080 | Spring Boot WebFlux + JPA |
| 模型层 | 推理服务 | 5000 | Flask + PyTorch |
| 数据层 | 数据库 | 3306 | MySQL 8.0 |
| 网关 | Nginx | 443 | SSL 终结、反向代理、静态缓存 |

---

## 技术栈

| 层级 | 技术 |
|------|------|
| **用户前端** | Vue 3.5 + TypeScript 5.9 + Vite 7 + Element Plus 2.13 + Pinia 3 + Vue Router 5 + Axios 1.13 + vue-i18n 9 |
| **管理前端** | 同上 + ECharts 6 + Hash 路由 |
| **后端** | Java 21 + Spring Boot 4.0.3 (WebFlux) + Spring Data JPA + JWT (jjwt 0.12.6) + WebSocket |
| **模型服务** | Python 3.11+ + PyTorch 2.7 + Flask 3 + 5 种变化检测网络 |
| **数据库** | MySQL 8.0（Hibernate 自动建表） |
| **生产网关** | Nginx（SSL、反向代理、30 天静态缓存） |

---

## 模块说明

### 1. 用户前端 — `renderer/`

```mermaid
flowchart LR
    Home["/ 首页"] --> Edit["/edit 单图检测"]
    Home --> Batch["/batch-edit 批量检测"]
    Home --> Console["/console API 控制台"]
    Home --> History["/task-history 任务历史"]
```

单图检测流程：上传 OPT+SAR → 选择模型 → 推理 → 预览二值掩码 + Jet 热力图 → 下载

主要能力：
- 中英文切换（vue-i18n）
- WebSocket 实时推送推理进度
- JSZip 批量打包下载
- 不强制登录，调用 API 时才提示

### 2. 管理前端 — `rendererAdmin/`

| 页面 | 功能 |
|------|------|
| `/login` | 管理员独立登录 |
| `/` | 仪表盘：统计卡片 + ECharts 图表（任务分布、趋势、模型使用频率） |
| `/users` | 用户列表、搜索、查看任务数 |
| `/tasks` | 全平台任务管理：筛选、详情、下载、删除 |
| `/task/:id` | 四图预览（OPT/SAR/结果/热力图） |
| `/review` | 审查并标记错误推理结果 |
| `/marks` | 标记记录管理：缩略图预览、批量下载 |
| `/models` | AI 模型 CRUD、启用/禁用、独立地址配置 |
| `/admins` | 管理员管理（仅 superadmin 可见） |

### 3. 后端 — `backend/`

Spring Boot 4.0.3 WebFlux 响应式后端，Java 21。

```mermaid
flowchart TB
    subgraph controllers [7 个 Controller]
        Auth["/auth — 用户认证"]
        Task["/tasks — 检测任务"]
        Model["/models — 模型列表"]
        ApiKey["/api-keys — API Key"]
        Admin["/admin/* — 管理后台"]
        OpenApi["/drawRoi — 对外接口"]
    end

    subgraph services [9 个 Service]
        Inference["InferenceService"]
        TaskService["TaskService"]
        others["UserService, AdminService, ..."]
    end

    controllers --> services
    Inference -->|WebClient| Flask["Flask :5000"]
    TaskService --> ws["WebSocket /ws/tasks/{taskId}"]
```

**设计规范：**

| 规范 | 说明 |
|------|------|
| 统一响应 | `{ code, message, data }` via `Mono<T>` |
| 分页格式 | `{ records, total, page, pageSize }` |
| JWT 双体系 | user `role=user`，admin `role=admin`，`/admin/*` 限 admin |
| 异步推理 | WebClient 非阻塞调用 Flask，不占 Netty 线程 |
| WebSocket | `/ws/tasks/{taskId}` 实时推送任务进度 |
| 自动建表 | `ddl-auto: update`，无需手动迁移 |

**7 个 Entity：** User, AdminUser, Task, TaskDetail, TaskDetailMark, Model, ApiKey

### 4. 模型服务 — `model/`

独立部署的 PyTorch + Flask 推理微服务，与业务后端完全解耦。

| 端点 | 说明 |
|------|------|
| `GET /health` | 健康检查 |
| `POST /predict/{model}/single` | 单图推理，返回 base64 JSON |
| `POST /predict/{model}/batch` | 批量推理，返回 ZIP 下载 |

**推理流程：**
```
Resize(256×256) → ToTensor → Normalize(0.5, 0.5) → forward
    → Sigmoid/Softmax → 阈值 0.5 → 二值掩码 + Jet 热力图
```

**模型加载**：按需加载、用完即毁，每次请求后 `torch.cuda.empty_cache()`。

**支持的 5 种网络：**

| 模型 | 特点 |
|------|------|
| BIT | ResNet-18 + Transformer，全局上下文建模 |
| DSIFN | 交互式特征融合双路网络 |
| FC-EF | 全卷积早期融合，轻量基线 |
| HAFF | 分层注意力特征融合 |
| DTCDSCN | 变化检测 + 语义分割双任务联合 |

### 5. 论文工具 — `paper/`

Markdown 转 Word 毕业设计说明书工具链（python-docx + PyMuPDF + matplotlib）。

---

## 快速开始

### 环境要求

| 软件 | 版本 |
|------|------|
| Node.js | >=22.12 或 ^20.19 |
| Java | 21 |
| Maven | 3.8+（或使用 mvnw） |
| MySQL | 8.0 |
| Python | 3.11 – 3.12 |
| PyTorch | 2.5+（推荐 CUDA 11.8） |

### 数据库

```sql
CREATE DATABASE drawroi CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

后端 Hibernate 会自动建表（`ddl-auto: update`），也可手动执行 `backend/db/schema.sql`。

### 安装依赖

```bash
# 前端
npm run install:all

# 后端
cd backend && ./mvnw.cmd install

# 模型服务
cd model && uv pip install -e .
# 需准备 predict_weights/{model_name}/config.yaml + best.pt
```

### 启动开发环境

```bash
# 方案一：一键启动（Windows）— 打开 4 个窗口
.\start-all.bat

# 方案二：npm 脚本（效果同上）
npm run dev

# 方案三：分别启动各服务（可只启动需要的）
npm run dev:model       # 模型服务 :5000
npm run dev:backend     # 后端 :8080
npm run dev:frontend    # 用户前端 :5173
npm run dev:admin       # 管理前端 :5174
```

**启动顺序**：MySQL > model(:5000) > backend(:8080) > renderer(:5173) + rendererAdmin(:5174)

### 构建

```bash
npm run build         # 开发模式构建（前端 API → localhost:8080）
npm run build:prd     # 生产模式构建（前端 API → api.drawroi.top）

# 两者均构建全部 3 个模块 → dist/
```

### 预览构建产物

```bash
npm run preview      # 启动 4 个服务（模型 + 后端 JAR + 前端 :5200/:5201）
```

---

## API 概览

### 对外推理接口（API Key 鉴权，免 JWT）

```bash
# 单图
curl -X POST http://localhost:8080/drawRoi \
  -H "Api-Key: sk-drawroi-..." \
  -F "opt_image=@before.png" -F "sar_image=@after.png" -F "model=BIT"

# 批量
curl -X POST http://localhost:8080/drawRoi \
  -H "Api-Key: sk-drawroi-..." \
  -F "zip_file=@images.zip" -F "model=BIT" --output results.zip
```

### 内部 API

| 模块 | 前缀 | 鉴权 |
|------|------|------|
| 用户认证 | `/auth` | 无 |
| 检测任务 | `/tasks` | User JWT |
| 模型列表 | `/models` | 无（公开） |
| API Key | `/api-keys` | User JWT |
| 管理后台 | `/admin/*` | Admin JWT |

完整文档见 Swagger UI：`http://localhost:8080/swagger-ui.html`

### WebSocket

`ws://host:8080/ws/tasks/{taskId}` — 任务进度实时推送。

---

## 数据库

| 表 | 关键字段 | 用途 |
|----|---------|------|
| `user` | id, email, password, nickname | 用户 |
| `admin_user` | id, email, password, role | 管理员（super/common） |
| `task` | id, user_id, type, status, progress | 检测任务 |
| `task_detail` | id, task_id, opt_url, sar_url, result_url, heatmap_url | 任务明细 |
| `task_detail_mark` | id, task_detail_id, note, marked_by | 错误标记 |
| `model` | id, name, display_name, enabled, base_url | 模型配置 |
| `api_key` | id, user_id, key, description, enabled | API Key |

---

## 配置

### 环境变量（生产必设）

| 变量 | 开发默认值 | 说明 |
|------|-----------|------|
| `DB_URL` | `localhost:3306/drawroi` | JDBC 连接串 |
| `DB_USER` | `root` | 数据库用户 |
| `DB_PASSWORD` | `123456` | 数据库密码 |
| `JWT_SECRET` | dev 默认密钥 | JWT 签名密钥 |
| `APP_BASE_URL` | `http://localhost:8080` | 后端公开地址 |

### 默认管理员

| 邮箱 | 密码 |
|------|------|
| `admin@drawroi.top` | `admin123` |

---

## 部署要点

- **JWT Secret**：生产环境必须通过环境变量覆盖，不要使用默认值
- **数据库密码**：生产环境务必修改
- **上传上限**：默认 500MB，`spring.servlet.multipart.max-file-size` 可调
- **CORS**：通过 `app.cors-allowed-origins` 配置（YAML 注入），开发默认 `["*"]`，生产改为具体域名
- **Nginx**：SSL 终结在 `drawroi.top`，SPA 通过 `try_files` 回退，静态资源缓存 30 天
- **WebSocket**：反向代理需正确转发 `/ws/tasks/{taskId}` 路径
- **GPU 显存**：模型每次推理后调用 `torch.cuda.empty_cache()`，不驻留显存
- **API Key**：前缀 `sk-drawroi-`，完整值仅在创建时显示一次
