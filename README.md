# DrawROI

> 跨模态洪水淹没范围变化检测全栈平台 — 支持光学（OPT）与合成孔径雷达（SAR）双时相影像的 AI 协同变化检测。

DrawROI 是一个面向遥感影像智能解译的跨模态洪水淹没范围变化检测全栈平台。系统覆盖从算法研发、工程部署到学术产出的完整闭环，提供单图洪水检测、批量 ZIP 洪水检测、多模型并行推理、结果人工标记审查等完整业务流程。

## 系统架构

![系统架构图](paper/output/diagrams/system_architecture.svg)

| 层 | 组件 | 端口 | 技术 |
|----|------|------|------|
| 展示层 | 用户前端 | 5173 | Vue 3 + Vite + Element Plus |
| 展示层 | 管理前端 | 5174 | Vue 3 + ECharts |
| 业务层 | 后端 API | 8080 | Spring Boot WebFlux + JPA |
| 模型层 | 推理服务 | 5000 | Flask + PyTorch |
| 数据层 | 数据库 | 3306 | MySQL 8.0 |
| 网关 | Nginx | 443 | SSL 终结、反向代理、静态缓存 |

## 模块说明

各模块详细文档见对应 README：

| 模块 | 文档 | 说明 |
|------|------|------|
| 用户前端 | [renderer/README.md](renderer/README.md) | 单图洪水检测、批量洪水检测、API 控制台 |
| 管理前端 | [rendererAdmin/README.md](rendererAdmin/README.md) | 仪表盘、用户/任务/模型管理、审查标记 |
| 后端 | [backend/README.md](backend/README.md) | REST API、JWT 双体系、WebSocket 推送 |
| 模型服务 | [model/README.md](model/README.md) | 推理 API、训练系统、5 种变化检测网络 |
| 论文工具 | [paper/README.md](paper/README.md) | Markdown→Word/PDF 转换工具链 |

## 目录结构

| 目录 | 说明 |
|------|------|
| `renderer/` | 用户前端 Vue 3 + TypeScript |
| `rendererAdmin/` | 管理端前端（同用户端 + ECharts + Hash 路由） |
| `backend/` | Spring Boot WebFlux 后端 API |
| `model/` | PyTorch 模型训练与 Flask 推理服务 |
| `conf/nginx/` | Nginx 生产配置文件 |
| `scripts/` | 开发/部署脚本 |
| `paper/` | 毕业论文 Markdown 源码及工具链 |
| `dist/` | 构建产物 |
| `data/` | 数据集（gitignored） |
| `docker-compose.yml` | Docker 生产编排（MySQL + Model + Backend + Nginx） |
| `DEPLOY.md` | 生产部署指南 |
| `start-all.bat` | Windows 开发环境一键启动 |
| `.gitignore` | Git 忽略规则 |

## 技术栈

| 层级 | 技术 |
|------|------|
| **用户前端** | Vue 3.5 + TypeScript 5.9 + Vite 7 + Element Plus 2.13 + Pinia 3 + Vue Router 5 + Axios 1.13 + vue-i18n 9 |
| **管理前端** | 同上 + ECharts 6 + Hash 路由 |
| **后端** | Java 21 + Spring Boot 4.0.3 (WebFlux) + Spring Data JPA + JWT (jjwt 0.12.6) + WebSocket |
| **模型服务** | Python 3.11+ + PyTorch 2.7 + Flask 3 + 5 种变化检测网络 |
| **数据库** | MySQL 8.0（Hibernate 自动建表） |
| **生产网关** | Nginx（SSL、反向代理、30 天静态缓存） |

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
```

### 启动开发环境

```bash
# 一键启动（Windows）
.\start-all.bat

# 或分别启动
npm run dev:model       # 模型服务 :5000
npm run dev:backend     # 后端 :8080
npm run dev:frontend    # 用户前端 :5173
npm run dev:admin       # 管理前端 :5174
```

**启动顺序**：MySQL > model(:5000) > backend(:8080) > renderer(:5173) + rendererAdmin(:5174)

### 构建

```bash
npm run build         # 开发模式构建
npm run build:prd     # 生产模式构建 → dist/
```

## 部署

生产环境访问地址：用户端 [https://drawroi.top](https://drawroi.top)、管理端 [https://drawroi.top/admin/](https://drawroi.top/admin/)。

部署方式详见 [DEPLOY.md](DEPLOY.md)。使用 docker-compose 编排（MySQL + Backend + Nginx），GPU 推理服务需独立部署于趋动云。

## API 概览

### API

| 模块 | 前缀 | 鉴权 |
|------|------|------|
| 用户认证 | `/auth` | 无 |
| 检测任务 | `/tasks` | User JWT |
| 模型列表 | `/models` | 无（公开） |
| API Key | `/api-keys` | User JWT |
| 管理后台 | `/admin/*` | Admin JWT |

完整 API 文档见 [backend/README.md](backend/README.md) 或 Swagger UI：`http://localhost:8080/swagger-ui.html`

### WebSocket

`ws://host:8080/ws/tasks/{taskId}` — 任务进度实时推送。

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

## 配置

### 环境变量（生产必设）

| 变量 | 开发默认值 | 说明 |
|------|-----------|------|
| `DB_URL` | `localhost:3306/drawroi` | JDBC 连接串 |
| `DB_USER` | `root` | 数据库用户 |
| `DB_PASSWORD` | `123456` | 数据库密码 |
| `JWT_SECRET` | `drawroi-default-jwt-secret-key-2026` | JWT 签名密钥 |
| `APP_BASE_URL` | `http://localhost:8080` | 后端公开地址 |

### 默认管理员

### 默认管理员

| 邮箱 | 密码 |
|------|------|
| `2214845593@qq.com` | `lqf045692` |
