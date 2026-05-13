# backend — 后端服务

drawRoi 后端服务，基于 Spring Boot 4.0.3 WebFlux（Java 21）的响应式非阻塞后端，提供 REST API、JWT 双体系认证、文件管理、任务调度、WebSocket 进度推送，并通过 WebClient 异步调用 PyTorch 推理服务。

---

## 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 语言 | Java | 21 |
| 框架 | Spring Boot (WebFlux) | 4.0.3 |
| ORM | Spring Data JPA + Hibernate | — |
| 数据库 | MySQL 8.0 | — |
| 认证 | JWT (HS256, jjwt) | 0.12.6 |
| 密码 | Spring Security Crypto (BCrypt, strength 12) | — |
| 文档 | springdoc-openapi (Swagger UI) | 3.0.2 |
| 图像 | webp-imageio | 0.2.2 |
| 工具 | commons-io, Lombok | 2.16.1 / latest |
| 测试 | H2 in-memory DB | — |

## 架构概览

```mermaid
flowchart TB
    subgraph controllers [Controller 层 · 7 个]
        Auth["/auth — 用户认证"]
        Task["/tasks — 检测任务"]
        Model["/models — 模型列表"]
        ApiKey["/api-keys — API Key 管理"]
        Admin["/admin/* — 管理后台"]
        OpenApi["/drawRoi — 对外推理接口"]
        Inference["/{modelName} — 统一推理入口"]
    end

    subgraph services [Service 层 · 9 个]
        UserService["UserService"]
        TaskService["TaskService"]
        InferenceService["InferenceService"]
        FileService["FileService"]
        AdminService["AdminService"]
        ModelService["ModelService"]
        ApiKeyService["ApiKeyService"]
        TaskSimulator["TaskSimulator"]
        TaskProgressPublisher["TaskProgressPublisher"]
    end

    subgraph entities [Entity 层 · 7 个]
        UserE["User"]
        AdminU["AdminUser"]
        TaskE["Task"]
        Detail["TaskDetail"]
        Mark["TaskDetailMark"]
        ModelE["Model"]
        Key["ApiKey"]
    end

    controllers --> services --> entities
    InferenceService -->|WebClient| Flask["model/api.py :5000"]
    TaskService --> ws["WebSocket: /ws/tasks/{taskId}"]
    TaskProgressPublisher --> ws
```

**核心设计模式：**

| 模式 | 说明 |
|------|------|
| 统一响应 | `{ code, message, data }` 结构，通过 WebFlux `Mono<T>` 异步返回 |
| 分页格式 | `{ records, total, page, pageSize }` |
| JWT 双体系 | user token 含 `role=user`，admin token 含 `role=admin`；`/admin/*` 路由限 admin |
| 异步推理 | `InferenceService` 通过 `WebClient` 非阻塞调用 Flask，不阻塞 Netty 线程 |
| WebSocket 推送 | `TaskProgressWebSocketHandler` 在 `/ws/tasks/{taskId}` 实时推送推理进度 |
| 自动建表 | `spring.jpa.hibernate.ddl-auto: update`，无需手动迁移 |
| 全局异常处理 | `GlobalExceptionHandler` 统一拦截业务异常，返回标准错误响应 |

## 目录结构

```
backend/
├── src/main/java/com/
│   ├── SpringbootSchemaApplication.java   # @SpringBootApplication 入口
│   ├── annotation/CurrentUser.java        # @CurrentUser 参数注解
│   ├── config/
│   │   ├── AppConfig.java                # app.* 属性绑定 + WebClient Bean + 目录初始化
│   │   └── WebFluxConfig.java            # CORS、静态资源 /pictures/**、WebSocket /ws/tasks/**
│   ├── controller/
│   │   ├── AuthController.java           # /auth/* — 用户注册/登录/登出/刷新/个人信息
│   │   ├── AdminController.java          # /admin/* — 管理员登录、用户/任务/标记/模型/管理员
│   │   ├── TaskController.java           # /tasks/* — 单图/批量检测任务 CRUD + 下载
│   │   ├── ModelController.java          # /models — 公开模型列表
│   │   ├── InferenceController.java      # /{modelName} — 用户端统一推理入口
│   │   ├── ApiKeyController.java         # /api-keys — API Key CRUD
│   │   └── OpenApiController.java        # /drawRoi — 对外开放推理（Api-Key header）
│   ├── dao/                              # 7 个 JPA Repository
│   ├── entity/                           # 7 个 JPA Entity + 11 个 VO/DTO
│   │   ├── User.java, AdminUser.java, Task.java, TaskDetail.java
│   │   ├── TaskDetailMark.java, Model.java, ApiKey.java
│   │   └── vo/ (R, PageResult, AuthResponse, EditTask, …)
│   ├── exception/BusinessException.java  # 业务异常
│   ├── filter/JwtAuthenticationFilter.java  # JWT 认证 WebFilter（@Order -1）
│   ├── handler/GlobalExceptionHandler.java  # @ControllerAdvice 全局异常处理
│   ├── interceptor/                      # 请求拦截器
│   ├── resolver/CurrentUserArgumentResolver.java  # @CurrentUser 参数解析
│   ├── service/
│   │   ├── UserService.java              # 用户注册/登录/刷新
│   │   ├── AdminService.java             # 管理端全部业务逻辑
│   │   ├── TaskService.java              # 任务创建（含文件保存）与管理
│   │   ├── InferenceService.java         # 调用 Flask 推理服务（WebClient）
│   │   ├── ModelService.java             # 模型 CRUD
│   │   ├── ApiKeyService.java            # API Key 管理 + 校验
│   │   ├── FileService.java              # 文件存储、WebP 转换、ZIP 打包
│   │   ├── TaskProgressPublisher.java    # WebSocket 进度发布（pub/sub）
│   │   └── TaskSimulator.java            # 异步推理执行器（ScheduledExecutorService）
│   ├── utils/
│   │   ├── JwtUtil.java                  # JWT 生成/解析（access + refresh）
│   │   ├── FileUtil.java                 # 文件操作（UUID 命名、ZIP、WebP 转换）
│   │   ├── PasswordUtil.java             # BCrypt (strength=12) 哈希 + 校验
│   │   └── NameUtil.java                 # 中文姓名解析（识别复姓）
│   └── ws/TaskProgressWebSocketHandler.java  # WebSocket 处理器（按 taskId 订阅）
├── src/main/resources/
│   ├── application.yml                   # 通用配置：JPA、文件上传上限、JWT 密钥+过期、Swagger
│   ├── application-dev.yml              # 开发环境：数据库 root/123456、路径、base-url、CORS
│   └── application-prod.yml             # 生产环境：全部通过环境变量注入
├── db/schema.sql                         # MySQL 建表脚本
├── compose.yaml                          # Docker Compose (MySQL，默认禁用)
├── pom.xml
└── mvnw / mvnw.cmd                       # Maven wrapper
```

## API 端点

### 用户认证 — `/auth`

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| POST | `/auth/register` | 无 | 注册 |
| POST | `/auth/login` | 无 | 登录 → 返回 access + refresh token |
| POST | `/auth/logout` | Bearer | 登出 |
| POST | `/auth/refresh` | 无 | 刷新 access token |
| GET | `/auth/me` | Bearer | 获取个人信息 |
| PUT | `/auth/me` | Bearer | 更新姓名/头像 |

### 任务 — `/tasks`

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| POST | `/tasks/single` | Bearer | 创建单图检测任务 (multipart: opt_image + sar_image) |
| POST | `/tasks/batch` | Bearer | 创建批量检测任务 (multipart: zip_file) |
| GET | `/tasks/{id}` | Bearer | 任务详情 |
| GET | `/tasks/{id}/status` | Bearer | 轮询任务进度（未使用 WebSocket 时的替代方案） |
| GET | `/tasks` | Bearer | 任务列表（分页、类型/状态/关键字筛选） |
| DELETE | `/tasks/{id}` | Bearer | 删除任务 |
| GET | `/tasks/{id}/download` | Bearer | 下载单图结果 (PNG) |
| GET | `/tasks/{id}/download/batch` | Bearer | 下载批量结果 (ZIP) |

### 管理后台 — `/admin`

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| POST | `/admin/login` | 无 | 管理员登录 |
| POST | `/admin/refresh` | 无 | 刷新管理员 token |
| GET | `/admin/me` | admin | 管理员信息 |
| GET | `/admin/users` | admin | 用户列表（分页、搜索） |
| GET | `/admin/tasks` | admin | 全部任务（分页、多维筛选） |
| GET | `/admin/tasks/{id}` | admin | 任务详情 |
| GET | `/admin/tasks/{id}/details` | admin | 任务明细列表 |
| DELETE | `/admin/tasks/{id}` | admin | 删除任务 |
| GET | `/admin/tasks/{id}/download` | admin | 下载结果 |
| GET | `/admin/stats` | admin | 系统统计数据 |
| POST | `/admin/tasks/{taskId}/details/{detailId}/mark` | admin | 标记错误结果 |
| DELETE | `/admin/tasks/{taskId}/details/{detailId}/mark` | admin | 取消标记 |
| POST | `/admin/marks/download` | admin | 下载已标记结果 (ZIP) |
| GET | `/admin/marks` | admin | 标记列表 |
| GET | `/admin/models` | admin | 模型列表 |
| POST | `/admin/models` | admin | 创建模型 |
| PUT | `/admin/models/{id}` | admin | 更新模型 |
| DELETE | `/admin/models/{id}` | admin | 删除模型 |
| GET | `/admin/adminlist` | admin | 管理员列表 |
| POST | `/admin/createadmin` | **superadmin** | 新建管理员 |
| DELETE | `/admin/deleteadmin/{id}` | **superadmin** | 删除管理员 |

### 公开接口

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| GET | `/models` | 无 | 获取在线模型列表 |
| POST | `/{modelName}` | Bearer | 用户端推理入口（multipart，自动判定单图/批量） |
| POST | `/drawRoi` | `Api-Key` header | 对外开放推理（单图返回 PNG，批量返回 ZIP） |

### WebSocket

| 路径 | 说明 |
|------|------|
| `ws://host:8080/ws/tasks/{taskId}` | 任务进度实时推送（JSON: `{code, data: {status, progress, ...}}`） |

### Swagger UI

地址：`http://localhost:8080/swagger-ui.html`

## 业务流程：单图检测

```mermaid
sequenceDiagram
    participant User as 用户前端
    participant Backend as Backend
    participant DB as MySQL
    participant Flask as Flask :5000

    User->>Backend: POST /tasks/single (OPT+SAR)
    Backend->>Backend: 保存图片到 uploads/
    Backend->>DB: 创建 Task + TaskDetail 记录
    Backend->>Flask: POST /predict/{model}/single (multipart)
    Flask->>Flask: 加载模型权重 → 推理
    Flask-->>Backend: JSON { mask_base64, heatmap_base64 }
    Backend->>Backend: 保存 mask + heatmap 文件
    Backend->>DB: 更新任务状态 (completed)
    Backend-->>User: WebSocket 推送进度
    User->>Backend: GET /tasks/{id}/download
```

## 数据库设计

| 表 | 关键字段 | 用途 |
|----|---------|------|
| `user` | id, email, password, nickname, avatar_url | 普通用户 |
| `admin_user` | id, email, password, role (0=common, 1=super) | 管理员 |
| `task` | id, user_id, task_name, type (single/batch), status, progress | 检测任务 |
| `task_detail` | id, task_id, opt_url, sar_url, result_url, heatmap_url, is_marked | 任务明细 |
| `task_detail_mark` | id, task_detail_id, note, marked_by, created_at | 错误标记 |
| `model` | id, name, display_name, enabled, base_url | AI 模型配置 |
| `api_key` | id, user_id, key, description, enabled | API Key |

## 文件存储命名规范

所有上传和生成的影像文件统一存储在 `pictures/` 目录下，按类型分目录：

```
pictures/
├── opt/          # 灾前光学影像
├── sar/          # 灾后 SAR 影像
├── result/       # 变化检测结果
└── heatmap/      # 概率热力图
```

**文件命名格式：`{userId}_{taskId}_{UUID}.webp`**

| 字段 | 说明 |
|------|------|
| `userId` | 上传用户 ID |
| `taskId` | 所属任务 ID |
| `UUID` | 32 位随机字符串，防重名 |

示例：`42_139_a3b8f1c2d4e5f6a7b8c9d0e1f2a3b4c5.webp`

**例外：批量任务的 result/heatmap**

批量任务的推理结果需按原始文件名匹配（推理服务返回结果以文件名关联），因此 result 和 heatmap 文件仍使用原始文件名（如 `1.webp`），不做随机化。

## 配置体系

三个 YAML 文件通过 Spring Profile 分层覆盖：

| 层级 | 文件 | 包含内容 |
|------|------|---------|
| 通用 | `application.yml` | JPA、文件上传上限、JWT 密钥+过期、Swagger |
| 开发 | `application-dev.yml` | 数据库连接、路径、base-url、CORS（默认激活） |
| 生产 | `application-prod.yml` | 全部通过环境变量注入 |

```yaml
# application.yml — 通用配置
spring.jpa.hibernate.ddl-auto: update           # 自动建表
spring.servlet.multipart.max-file-size: 500MB    # 上传上限
jwt.secret: ${JWT_SECRET:drawroi-default-secret-key-...}   # 密钥
jwt.expiration: 86400                           # access token 有效期（秒），86400 = 1天
jwt.refresh-expiration: 604800                  # refresh token 有效期（秒），604800 = 7天
```

开发环境默认使用 `spring.profiles.active: dev`。关键环境变量：

| 变量 | 默认值（dev） | 说明 |
|------|-------------|------|
| `DB_URL` | `localhost:3306/drawroi` | JDBC 连接串 |
| `DB_USER` | `root` | 数据库用户 |
| `DB_PASSWORD` | `123456` | 数据库密码 |
| `JWT_SECRET` | dev 默认 | JWT 签名密钥 |
| `APP_BASE_URL` | `http://localhost:8080` | 后端公开地址 |

## 依赖关系

| 方向 | 模块 | 方式 |
|------|------|------|
| **被调用 ←** | `renderer` (:5173) | HTTP REST + WebSocket |
| **被调用 ←** | `rendererAdmin` (:5174) | HTTP REST |
| **调用 →** | `model/api.py` (:5000) | HTTP multipart (WebClient) |
| **依赖** | MySQL 8.0 | JDBC |

## 启动

```bash
cd backend
# 确保 MySQL 已运行且 drawroi 数据库已创建
./mvnw spring-boot:run -Dspring-boot.run.profiles=dev
# Swagger UI → http://localhost:8080/swagger-ui.html
```

启动顺序：MySQL → Flask(:5000) → backend(:8080)
