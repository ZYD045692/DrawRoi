# backend — 后端服务

drawRoi 后端服务，基于 Spring Boot WebFlux 提供 REST API、JWT 认证、文件管理、任务调度及 WebSocket 进度推送，并代理调用 PyTorch 推理服务。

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

## 目录结构

```
backend/drawroi/
├── src/main/java/com/
│   ├── SpringbootSchemaApplication.java   # @SpringBootApplication 入口
│   ├── annotation/CurrentUser.java        # @CurrentUser 参数注解
│   ├── config/
│   │   ├── AppConfig.java                # app.* 属性绑定 + WebClient Bean + 目录初始化
│   │   └── WebFluxConfig.java            # CORS、静态资源 /pictures/**、WebSocket /ws/tasks/**
│   ├── controller/
│   │   ├── AuthController.java           # /auth/* — 用户注册/登录/登出/刷新/个人信息
│   │   ├── AdminController.java          # /admin/* — 管理登录、用户/任务/标记/模型/管理员
│   │   ├── TaskController.java           # /tasks/* — 单图/批量检测任务 CRUD + 下载
│   │   ├── ModelController.java          # /models — 公开模型列表
│   │   ├── InferenceController.java      # /{modelName} — 用户端统一推理入口（multipart）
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
│   ├── application.yml                   # 数据库、JWT、文件路径、Flask 地址
├── db/schema.sql                         # MySQL 建表脚本
├── compose.yaml                          # Docker Compose (MySQL，默认禁用)
├── pom.xml
└── mvnw / mvnw.cmd                       # Maven wrapper
```

## 对外接口（API 端点）

### 用户认证 — `/auth`

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| POST | `/auth/register` | 无 | 注册 |
| POST | `/auth/login` | 无 | 登录 → access + refresh token |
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
| GET | `/tasks/{id}/status` | Bearer | 轮询任务进度 |
| GET | `/tasks` | Bearer | 任务列表（分页、类型/状态/关键字筛选） |
| DELETE | `/tasks/{id}` | Bearer | 删除任务 |
| GET | `/tasks/{id}/download` | Bearer | 下载单图结果 (PNG) |
| GET | `/tasks/{id}/download/batch` | Bearer | 下载批量结果 (ZIP) |

### 管理 — `/admin`

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| POST | `/admin/login` | 无 | 管理员登录 |
| POST | `/admin/refresh` | 无 | 刷新管理员 token |
| GET | `/admin/me` | admin Bearer | 管理员信息 |
| GET | `/admin/users` | admin Bearer | 用户列表（分页、搜索） |
| GET | `/admin/tasks` | admin Bearer | 全部任务（分页、多维筛选） |
| GET | `/admin/tasks/{id}` | admin Bearer | 任务详情 |
| GET | `/admin/tasks/{id}/details` | admin Bearer | 任务明细列表 |
| DELETE | `/admin/tasks/{id}` | admin Bearer | 删除任务 |
| GET | `/admin/tasks/{id}/download` | admin Bearer | 下载结果 |
| GET | `/admin/stats` | admin Bearer | 系统统计数据 |
| POST | `/admin/tasks/{taskId}/details/{detailId}/mark` | admin Bearer | 标记错误结果 |
| DELETE | `/admin/tasks/{taskId}/details/{detailId}/mark` | admin Bearer | 取消标记 |
| POST | `/admin/marks/download` | admin Bearer | 下载已标记结果 (ZIP) |
| GET | `/admin/marks` | admin Bearer | 标记列表 |
| GET | `/admin/models` | admin Bearer | 模型列表 |
| POST | `/admin/models` | admin Bearer | 创建模型 |
| PUT | `/admin/models/{id}` | admin Bearer | 更新模型 |
| DELETE | `/admin/models/{id}` | admin Bearer | 删除模型 |
| GET | `/admin/adminlist` | admin Bearer | 管理员列表 |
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

- 地址：`http://localhost:8080/swagger-ui.html`

## 依赖关系

| 方向 | 模块 | 方式 |
|------|------|------|
| **被调用 ←** | `renderer` (:5173) | HTTP REST + WebSocket（任务进度推送 `/ws/tasks/{taskId}`） |
| **被调用 ←** | `rendererAdmin` (:5174) | HTTP REST |
| **调用 →** | `model/api.py` (:5000) | HTTP multipart（WebClient），端点 `/predict/{model}/single`、`/predict/{model}/batch` |
| **依赖** | MySQL 8.0 | JDBC（`localhost:3306/drawroi`） |

## 配置要点

`application.yml` 关键项：

```yaml
spring.datasource.url: jdbc:mysql://localhost:3306/drawroi   # 数据库
app.default-endpoint-url: http://localhost:5000                # Flask 推理地址
jwt.secret: ${JWT_SECRET:drawroi-default-secret-key-...}      # JWT 签名密钥
jwt.token-expiration: 1800000                                  # 30 分钟
jwt.refresh-expiration: 604800000                              # 7 天
spring.servlet.multipart.max-file-size: 500MB                  # 文件上传上限
```

## 启动

```bash
cd backend/drawroi

# 1. 确保 MySQL 已运行，数据库 drawroi 已创建
# 2. 启动后端
./mvnw spring-boot:run

# 或在 IDE 中运行 SpringbootSchemaApplication.java

# Hibernate ddl-auto: update 会自动建表/更新表结构
```

**启动顺序依赖**：MySQL 必须先于后端启动；Flask（:5000）建议先于后端或同时启动，推理接口调用时才需要。
