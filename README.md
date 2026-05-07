# DrawROI

> 遥感影像变化检测全栈平台 — 支持光学（OPT）与合成孔径雷达（SAR）双时相影像的 AI 协同变化检测。

## 整体架构

```
                      ┌─────────────────────┐
                      │      MySQL 8.0       │
                      │   (localhost:3306)   │
                      └──────────┬──────────┘
                                 │ JDBC
            ┌────────────────────┼────────────────────┐
            │                    ▼                    │
┌───────────┴───────────┐  ┌─────────────┐  ┌────────┴──────────┐
│  `renderer/`          │  │  `backend/`  │  │  `rendererAdmin/`  │
│  Vue 3 用户前端 :5173  │──│  Spring Boot │──│  Vue 3 管理前端     │
│  无登录守卫            │  │  WebFlux     │  │  :5174             │
│                        │  │  :8080       │  │  需登录守卫         │
└────────────────────────┘  └──────┬───────┘  └───────────────────┘
                                   │ HTTP multipart
                                   │ /predict/{model}/single
                                   │ /predict/{model}/batch
                                   ▼
                         ┌─────────────────────┐
                         │  `model/api.py`      │
                         │  Flask + PyTorch     │
                         │  :5000               │
                         │  BIT/DSIFN/DTCDSCN…  │
                         └─────────────────────┘
```

## 目录结构

```
drawRoi/
├── `renderer/`                # 用户前端 (Vue 3 + Element Plus + Pinia)
│   ├── src/views/             # 首页、单图检测、批量检测、控制台、任务历史
│   ├── src/stores/auth.ts     # JWT 登录态管理
│   ├── src/api/service.ts     # 后端 API 调用封装
│   ├── src/i18n/              # 中英文国际化
│   └── src/utils/message.ts   # 统一消息管理（3 秒去重）
├── `rendererAdmin/`           # 管理前端 (Vue 3 + Element Plus + ECharts)
│   ├── src/views/             # 登录、仪表盘、用户/任务/标记/模型/管理员管理
│   ├── src/stores/adminAuth.ts # 管理员 JWT 登录态
│   └── ...
├── `backend/drawroi/`         # Spring Boot 4.0.3 WebFlux 后端
│   ├── src/main/java/com/
│   │   ├── controller/        # 7 个 REST Controller
│   │   ├── service/           # 业务逻辑（含 InferenceService 调用 Flask）
│   │   ├── filter/            # JWT 认证 WebFilter
│   │   ├── ws/                # WebSocket 任务进度推送
│   │   └── entity/vo/         # VO/DTO 响应模型
│   └── src/main/resources/application.yml
├── `model/`                   # PyTorch 推理 + 训练
│   ├── api.py                 # Flask 推理服务（单图 + 批量，端口 5000）
│   ├── models/                # 7 种变化检测网络实现
│   ├── train.py               # 训练脚本（YAML 配置驱动）
│   ├── predict_weights/       # 推理权重（按模型分目录）
│   └── utils/                 # 数据加载、损失函数、评估指标
├── `scripts/`                 # 独立启动批处理（分模块启动）
├── `paper/`                   # 毕业设计说明书生成工具（Markdown → Word）
├── `others/`                  # Logo、背景图等静态资源
├── `nginx.conf`               # Nginx 生产配置（SSL + 反向代理）
├── `deploy.sh`                # Linux 部署脚本
├── `start-all.bat`            # Windows 一键启动脚本
└── `README.md`                # 本文件
```

## 技术栈总览

| 层级 | 技术 |
|------|------|
| **用户前端** | Vue 3.5 + TypeScript 5.9 + Vite 7 + Element Plus 2.13 + Pinia 3 + Vue Router 5 + Axios 1.13 + vue-i18n 9 |
| **管理前端** | Vue 3.5 + TypeScript 5.9 + Vite 7 + Element Plus 2.13 + Pinia 3 + Vue Router 5 + ECharts 6 + vue-echarts 8 |
| **后端** | Java 21 + Spring Boot 4.0.3 (WebFlux) + Spring Data JPA + JWT (jjwt 0.12.6) + MySQL 8.0 + WebSocket |
| **模型服务** | Python 3.11+ + PyTorch 2.7 (CUDA 11.8) + Flask 3 + BIT/DSIFN/DTCDSCN/FC-EF/HAFF |
| **生产网关** | Nginx (SSL 终结、反向代理、静态资源) |

## 模块关系

### 调用链路

```
用户浏览器                   管理员浏览器
       │                             │
       │ HTTP REST + WebSocket        │ HTTP REST
       │                             │
       ├──────────┬──────────────────┘
       │          ▼
       ▼    backend (:8080)
       │
       │ HTTP multipart (WebClient)
       ▼
   model/api.py (:5000)
```

### 启动顺序

| 序号 | 组件 | 端口 | 依赖条件 |
|------|------|------|----------|
| 1 | MySQL 8.0 | 3306 | 无 |
| 2 | `model/api.py` | 5000 | PyTorch 环境 |
| 3 | `backend` | 8080 | MySQL + Flask 就绪 |
| 4 | `renderer` | 5173 | backend 就绪（可同时） |
| 5 | `rendererAdmin` | 5174 | backend 就绪（可同时） |

### 跨模块通信

| 通信对 | 协议 | 格式 | 方向 |
|--------|------|------|------|
| 前端 ↔ 后端 | HTTP REST | JSON | 双向 |
| 用户前端 ← 后端 | WebSocket | JSON | 推送（任务进度） |
| 后端 → Flask | HTTP multipart | 文件 + 表单 | 请求 |
| Flask → 后端 | HTTP 响应 | JSON / binary ZIP | 响应 |

## 环境要求

### 开发环境

| 软件 | 版本 | 用途 |
|------|------|------|
| Node.js | ≥22.12 或 ^20.19 | 前端构建 |
| Java | 21 | 后端编译与运行 |
| Maven | 3.8+（或 `mvnw` 自动下载） | 后端依赖管理 |
| MySQL | 8.0 | 数据持久化 |
| Python | 3.11 – 3.12 | 模型推理 |
| PyTorch | 2.5+（推荐 CUDA 11.8） | GPU 推理，无 GPU 可用 CPU |

### 生产环境

- Nginx 1.20+ 用于 SSL 终结与反向代理（参考 `nginx.conf`）
- 前端静态文件由 Nginx 直接提供（`renderer/dist/`、`rendererAdmin/dist/`）
- 后端可部署为 JAR 或 Docker 容器

## 安装

### 数据库

```sql
CREATE DATABASE drawroi CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

后端使用 `spring.jpa.hibernate.ddl-auto: update` 自动建表/更新结构，首次启动即可完成表初始化。手动建表可参考 `backend/drawroi/db/schema.sql`。

### 模型服务

```bash
cd model
# 使用 uv（推荐，已配置清华源 + PyTorch 官方 CUDA 源）
uv pip install -e .

# 或 pip
pip install -r requirements.txt

# 确保 predict_weights/{model_name}/ 下有 config.yaml + best.pt
```

### 后端

修改 `backend/drawroi/src/main/resources/application.yml` 中的数据库连接信息：

```yaml
spring.datasource:
  url: jdbc:mysql://localhost:3306/drawroi?useUnicode=true&characterEncoding=UTF-8&serverTimezone=Asia/Shanghai
  username: root
  password: your_password
```

### 前端

```bash
cd renderer && npm install
cd rendererAdmin && npm install
```

## 启动

### 一键启动（Windows）

双击 `start-all.bat`，将依次打开 4 个命令行窗口启动全部服务，按任意键统一停止。

### 分别启动

```bash
# 终端 1：推理服务
cd model
python api.py                         # → http://localhost:5000

# 终端 2：后端
cd backend/drawroi
./mvnw spring-boot:run                # → http://localhost:8080

# 终端 3：用户前端
cd renderer
npm run dev                           # → http://localhost:5173

# 终端 4：管理前端
cd rendererAdmin
npm run dev                           # → http://localhost:5174
```

### 生产部署

```bash
# 前端构建
cd renderer && npm run build          # → dist/
cd rendererAdmin && npm run build     # → dist/

# 后端打包
cd backend/drawroi && ./mvnw package  # → target/drawroi-0.0.1-SNAPSHOT.jar

# Nginx 配置参考 nginx.conf
```

### 默认管理员

| 邮箱 | 密码 |
|------|------|
| `admin@drawroi.top` | `admin123` |

## API 说明

### 推理接口（对外）

用于第三方系统集成，通过 API Key 鉴权（无 JWT）。

**端点**：`POST http://localhost:8080/drawRoi`

**请求头**：
```
Api-Key: sk-drawroi-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**单图推理**（`multipart/form-data`）：
```
opt_image:  <灾前光学图像文件>
sar_image:  <灾后 SAR 图像文件>
model:      BIT
```

响应：`image/png` 二进制流（变化掩码）。

**批量推理**（`multipart/form-data`）：
```
zip_file:  <含 A/ 和 B/ 目录的 ZIP 文件>
model:     BIT
```

响应：`application/zip` 下载，内含 `result/` 和 `heatmap/` 目录。

### 用户端 API（需 JWT Bearer Token）

| 模块 | 路径前缀 | 说明 |
|------|----------|------|
| 认证 | `/auth` | 注册、登录、登出、刷新 Token |
| 任务 | `/tasks` | 创建/查看/删除检测任务、下载结果 |
| 模型 | `/models` | 获取可用模型列表（公开） |
| API Key | `/api-keys` | 管理个人 API Key |

### 管理端 API（需管理员 JWT）

| 路径 | 说明 |
|------|------|
| `POST /admin/login` | 管理员登录 |
| `GET /admin/users` | 用户列表 |
| `GET /admin/tasks` | 任务列表（多维筛选） |
| `GET /admin/tasks/{id}/details` | 任务明细（含 marking 状态） |
| `GET /admin/stats` | 仪表盘统计数据 |
| `POST /admin/tasks/{taskId}/details/{detailId}/mark` | 标记错误推理结果 |
| `GET/POST/PUT/DELETE /admin/models` | 模型 CRUD |
| `GET/POST/DELETE /admin/adminlist` | 管理员管理（创建/删除仅 superadmin） |
| `POST /admin/marks/download` | 下载已标记结果 ZIP |

完整端点列表见 `backend/README.md` 或 Swagger UI：`http://localhost:8080/swagger-ui.html`。

## 配置与部署注意事项

| 关注点 | 说明 |
|------|------|
| **JWT Secret** | 默认 `drawroi-default-secret-key-drawroi-backend`，生产环境必须通过 `JWT_SECRET` 环境变量覆盖 |
| **数据库密码** | 默认 `root/123456`，生产环境必须修改 |
| **文件上传上限** | 后端默认 `500MB`，可通过 `spring.servlet.multipart.max-file-size` 调整 |
| **Flask 推理地址** | 默认 `http://localhost:5000`，每个模型可通过 `endpoint_url` 字段指向独立服务实例 |
| **CORS** | 开发环境允许所有来源，生产部署应限制为实际域名 |
| **API Key 前缀** | `sk-drawroi-`，创建后仅显示一次完整值，列表返回脱敏格式 |
| **管理员路由** | 管理端使用 Hash 路由，Nginx 无需回退配置 |
| **WebSocket** | `/ws/tasks/{taskId}` 路径需在反向代理中正确转发 |
| **静态文件** | `/pictures/**` 映射到本地 `pictures/` 目录，存储 opt/sar/result/heatmap 四种图像 |
| **GPU 内存** | 模型推理服务按需加载、用完即毁，每个请求完成后立即 `torch.cuda.empty_cache()` |

## 模型训练

支持通过 YAML 配置文件驱动训练，7 种模型架构、4 种优化器、5 种学习率调度器可选。

```bash
cd model
python train.py --config train_config/BIT.yaml
```

详见 `model/README.md`。

## 许可

本项目为毕业设计作品，仅供学习和参考。
