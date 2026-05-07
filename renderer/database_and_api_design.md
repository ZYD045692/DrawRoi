# DrawROI 数据库设计 & API 接口规范

> **版本**: v1.1.0
> **最后更新**: 2026-04-22
> **适用项目**: DrawROI — 基于 AI 的 OPT/SAR 图像变化检测工作站
> **Base URL**: `http://localhost:8080`

---

## 目录

- [1. 系统概述](#1-系统概述)
- [2. 数据库设计](#2-数据库设计)
  - [2.1 ER 图](#21-er-图)
  - [2.2 表结构定义](#22-表结构定义)
- [3. API 接口规范](#3-api-接口规范)
  - [3.1 通用约定](#31-通用约定)
  - [3.2 认证模块](#32-认证模块)
  - [3.3 模型管理模块](#33-模型管理模块)
  - [3.4 检测任务模块](#34-检测任务模块)
  - [3.5 任务历史模块](#35-任务历史模块)
  - [3.6 文件管理模块](#36-文件管理模块)
  - [3.7 开放 API 模块](#37-开放-api-模块)
  - [3.8 WebSocket 实时推送](#38-websocket-实时推送)
- [4. 前端数据模型映射](#4-前端数据模型映射)

---

## 1. 系统概述

DrawROI 是一个 AI 驱动的 OPT/SAR 遥感图像变化检测工作站。系统支持：

| 功能模块 | 说明 | 对应前端路由 |
|:---------|:-----|:------------|
| **用户认证** | 注册、登录、个人信息管理 | Navbar `AuthStatus` |
| **单图检测** | 上传一对 OPT/SAR 图像，选择模型，执行变化检测 | `/edit` |
| **批量检测** | 上传 ZIP 文件包含多对图像，批量执行检测 | `/batch-edit` |
| **任务历史** | 查看、筛选、下载历史检测结果 | `/task-history` |
| **API 文档** | 开放 API 的在线文档与调试 | `/api` |

---

## 2. 数据库设计

### 2.1 ER 图

```mermaid
erDiagram
    USER ||--o{ API_KEY : "拥有"
    USER ||--o{ TASK : "创建"
    TASK ||--o{ TASK_DETAIL : "包含"
    TASK }o--|| MODEL : "使用"

    USER {
        bigint id PK "主键"
        varchar name "用户名"
        varchar first_name "名（后端根据name计算）"
        varchar last_name "姓（后端根据name计算）"
        varchar email UK "邮箱（唯一）"
        varchar password_hash "密码哈希"
        varchar avatar_url "头像链接"
        timestamp created_at "创建时间"
        timestamp updated_at "更新时间"
    }

    API_KEY {
        bigint id PK "主键"
        bigint user_id FK "所属用户"
        varchar key_value UK "API Key 值（唯一）"
        varchar name "密钥名称"
        timestamp created_at "创建时间"
        timestamp expires_at "过期时间"
        tinyint status "状态 0:禁用 1:启用"
    }

    MODEL {
        bigint id PK "主键"
        varchar name UK "模型名称（唯一）"
        varchar description "模型描述"
        varchar endpoint_url "模型推理端点"
        varchar version "模型版本"
        tinyint status "状态 0:下线 1:在线"
        timestamp created_at "创建时间"
        timestamp updated_at "更新时间"
    }

    TASK {
        bigint id PK "主键"
        bigint user_id FK "创建用户"
        bigint model_id FK "使用模型"
        varchar name "任务名称"
        enum task_type "任务类型: single/batch"
        int total_count "总图像对数（batch时有效）"
        int processed_count "已处理数"
        tinyint status "状态 0:待处理 1:处理中 2:已完成 3:失败"
        timestamp created_at "创建时间"
        timestamp completed_at "完成时间"
    }

    TASK_DETAIL {
        bigint id PK "主键"
        bigint task_id FK "所属任务"
        varchar name "图像对名称"
        varchar opt_image_url "OPT 图像存储路径"
        varchar sar_image_url "SAR 图像存储路径"
        varchar result_url "检测结果图路径"
        varchar result_heatmap_url "热力图路径"
        tinyint status "状态 0:待处理 1:处理中 2:已完成 3:失败"
        varchar error_message "错误信息"
        timestamp created_at "创建时间"
        timestamp completed_at "完成时间"
    }
```

### 2.2 表结构定义

#### 2.2.1 `user` — 用户表

| 列名 | 类型 | 约束 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `id` | `BIGINT` | `PK, AUTO_INCREMENT` | — | 主键 |
| `name` | `VARCHAR(100)` | `NOT NULL` | — | 用户名/昵称（后端据此解析 firstName/lastName） |
| `first_name` | `VARCHAR(50)` | `NOT NULL` | — | 名，后端根据 `name` 自动计算 |
| `last_name` | `VARCHAR(50)` | `NOT NULL` | — | 姓，后端根据 `name` 自动计算 |
| `email` | `VARCHAR(255)` | `NOT NULL, UNIQUE` | — | 邮箱（登录凭证） |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | — | BCrypt 加密密码 |
| `avatar_url` | `VARCHAR(500)` | `NULL` | `NULL` | 头像 URL（通过 `PUT /auth/me` 传入 URL 字符串更新） |
| `created_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP` | 创建时间 |
| `updated_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP ON UPDATE` | 更新时间 |

```sql
CREATE TABLE `user` (
  `id`            BIGINT        NOT NULL AUTO_INCREMENT,
  `name`          VARCHAR(100)  NOT NULL,
  `first_name`    VARCHAR(50)   NOT NULL,
  `last_name`     VARCHAR(50)   NOT NULL,
  `email`         VARCHAR(255)  NOT NULL,
  `password_hash` VARCHAR(255)  NOT NULL,
  `avatar_url`    VARCHAR(500)  DEFAULT NULL,
  `created_at`    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at`    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
```

---

#### 2.2.2 `api_key` — API 密钥表

| 列名 | 类型 | 约束 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `id` | `BIGINT` | `PK, AUTO_INCREMENT` | — | 主键 |
| `user_id` | `BIGINT` | `FK → user.id, NOT NULL` | — | 所属用户 |
| `key_value` | `VARCHAR(64)` | `NOT NULL, UNIQUE` | — | API Key（格式: `sk-drawroi-xxx`） |
| `name` | `VARCHAR(100)` | `NOT NULL` | `'default'` | 密钥名称 |
| `status` | `TINYINT` | `NOT NULL` | `1` | 0=禁用, 1=启用 |
| `created_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP` | 创建时间 |
| `expires_at` | `TIMESTAMP` | `NULL` | `NULL` | 过期时间，NULL表示永不过期 |

```sql
CREATE TABLE `api_key` (
  `id`         BIGINT       NOT NULL AUTO_INCREMENT,
  `user_id`    BIGINT       NOT NULL,
  `key_value`  VARCHAR(64)  NOT NULL,
  `name`       VARCHAR(100) NOT NULL DEFAULT 'default',
  `status`     TINYINT      NOT NULL DEFAULT 1,
  `created_at` TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `expires_at` TIMESTAMP    DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_key_value` (`key_value`),
  KEY `idx_user_id` (`user_id`),
  CONSTRAINT `fk_api_key_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='API密钥表';
```

---

#### 2.2.3 `model` — AI 模型表

| 列名 | 类型 | 约束 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `id` | `BIGINT` | `PK, AUTO_INCREMENT` | — | 主键 |
| `name` | `VARCHAR(50)` | `NOT NULL, UNIQUE` | — | 模型名称（如 `Max`, `Pro`） |
| `description` | `VARCHAR(255)` | `NULL` | `NULL` | 模型说明 |
| `endpoint_url` | `VARCHAR(500)` | `NOT NULL` | — | 推理服务端点 URL |
| `version` | `VARCHAR(20)` | `NOT NULL` | `'1.0'` | 模型版本号 |
| `status` | `TINYINT` | `NOT NULL` | `1` | 0=下线, 1=在线 |
| `created_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP` | 创建时间 |
| `updated_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP ON UPDATE` | 更新时间 |

```sql
CREATE TABLE `model` (
  `id`            BIGINT       NOT NULL AUTO_INCREMENT,
  `name`          VARCHAR(50)  NOT NULL,
  `description`   VARCHAR(255) DEFAULT NULL,
  `endpoint_url`  VARCHAR(500) NOT NULL,
  `version`       VARCHAR(20)  NOT NULL DEFAULT '1.0',
  `status`        TINYINT      NOT NULL DEFAULT 1,
  `created_at`    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at`    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI模型表';
```

---

#### 2.2.4 `task` — 任务表

| 列名 | 类型 | 约束 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `id` | `BIGINT` | `PK, AUTO_INCREMENT` | — | 主键 |
| `user_id` | `BIGINT` | `FK → user.id, NOT NULL` | — | 创建用户 |
| `model_id` | `BIGINT` | `FK → model.id, NOT NULL` | — | 使用的 AI 模型 |
| `name` | `VARCHAR(255)` | `NOT NULL` | — | 任务名称 |
| `task_type` | `ENUM('single','batch')` | `NOT NULL` | — | 任务类型 |
| `total_count` | `INT` | `NOT NULL` | `1` | 总图像对数（single=1） |
| `processed_count` | `INT` | `NOT NULL` | `0` | 已处理图像对数 |
| `status` | `TINYINT` | `NOT NULL` | `0` | 0=待处理, 1=处理中, 2=已完成, 3=失败 |
| `created_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP` | 创建时间 |
| `completed_at` | `TIMESTAMP` | `NULL` | `NULL` | 完成时间 |

```sql
CREATE TABLE `task` (
  `id`              BIGINT                    NOT NULL AUTO_INCREMENT,
  `user_id`         BIGINT                    NOT NULL,
  `model_id`        BIGINT                    NOT NULL,
  `name`            VARCHAR(255)              NOT NULL,
  `task_type`       ENUM('single', 'batch')   NOT NULL,
  `total_count`     INT                       NOT NULL DEFAULT 1,
  `processed_count` INT                       NOT NULL DEFAULT 0,
  `status`          TINYINT                   NOT NULL DEFAULT 0 COMMENT '0=待处理, 1=处理中, 2=已完成, 3=失败',
  `created_at`      TIMESTAMP                 NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `completed_at`    TIMESTAMP                 DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_status` (`status`),
  KEY `idx_created_at` (`created_at`),
  CONSTRAINT `fk_task_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_task_model` FOREIGN KEY (`model_id`) REFERENCES `model` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='检测任务表';
```

---

#### 2.2.5 `task_detail` — 任务明细表

| 列名 | 类型 | 约束 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `id` | `BIGINT` | `PK, AUTO_INCREMENT` | — | 主键 |
| `task_id` | `BIGINT` | `FK → task.id, NOT NULL` | — | 所属任务 |
| `name` | `VARCHAR(255)` | `NOT NULL` | — | 图像对名称。单图任务取 **opt 图像文件名去除后缀** |
| `opt_image_url` | `VARCHAR(500)` | `NOT NULL` | — | OPT 光学图像存储路径（`/pictures/...`） |
| `sar_image_url` | `VARCHAR(500)` | `NOT NULL` | — | SAR 图像存储路径（`/pictures/...`） |
| `result_url` | `VARCHAR(500)` | `NULL` | `NULL` | 变化检测结果图路径（`/pictures/...`） |
| `result_heatmap_url` | `VARCHAR(500)` | `NULL` | `NULL` | 热力图路径（`/pictures/...`） |
| `status` | `TINYINT` | `NOT NULL` | `0` | 0=待处理, 1=处理中, 2=已完成, 3=失败 |
| `error_message` | `VARCHAR(1000)` | `NULL` | `NULL` | 失败时的错误信息 |
| `created_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP` | 创建时间 |
| `completed_at` | `TIMESTAMP` | `NULL` | `NULL` | 完成时间 |

```sql
CREATE TABLE `task_detail` (
  `id`                 BIGINT       NOT NULL AUTO_INCREMENT,
  `task_id`            BIGINT       NOT NULL,
  `name`               VARCHAR(255) NOT NULL,
  `opt_image_url`      VARCHAR(500) NOT NULL,
  `sar_image_url`      VARCHAR(500) NOT NULL,
  `result_url`         VARCHAR(500) DEFAULT NULL,
  `result_heatmap_url` VARCHAR(500) DEFAULT NULL,
  `status`             TINYINT      NOT NULL DEFAULT 0 COMMENT '0=待处理, 1=处理中, 2=已完成, 3=失败',
  `error_message`      VARCHAR(1000) DEFAULT NULL,
  `created_at`         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `completed_at`       TIMESTAMP    DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_task_id` (`task_id`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_detail_task` FOREIGN KEY (`task_id`) REFERENCES `task` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='任务明细表';
```

---

## 3. API 接口规范

### 3.1 通用约定

#### 3.1.1 请求协议

| 项目 | 说明 |
|:-----|:-----|
| **协议** | HTTP（开发环境） |
| **Base URL** | `http://localhost:8080` |
| **Content-Type** | `application/json`（文件上传使用 `multipart/form-data`） |
| **认证方式** | Web 端使用 `Authorization: Bearer <JWT>`；开放 API 使用 `X-Api-Key: <key>` |
| **字符编码** | UTF-8 |

#### 3.1.2 统一响应格式

**成功响应**:

```json
{
  "code": 200,
  "message": "success",
  "data": { ... },
  "timestamp": 1713081090000
}
```

**分页响应**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "list": [ ... ],
    "pagination": {
      "page": 1,
      "pageSize": 20,
      "total": 128,
      "totalPages": 7
    }
  },
  "timestamp": 1713081090000
}
```

**错误响应**:

```json
{
  "code": 401,
  "message": "未登录或登录已过期",
  "data": null,
  "timestamp": 1713081090000
}
```

#### 3.1.3 HTTP 状态码约定

| 状态码 | 含义 | 使用场景 |
|:------|:-----|:---------|
| `200` | 成功 | 请求处理成功 |
| `201` | 已创建 | 资源创建成功（POST） |
| `400` | 请求错误 | 参数校验失败、格式错误 |
| `401` | 未授权 | Token/API Key 无效或过期 |
| `403` | 禁止访问 | 权限不足 |
| `404` | 不存在 | 资源未找到 |
| `413` | 请求体过大 | 上传文件超出限制 |
| `500` | 服务器错误 | 服务端内部异常 |

---

### 3.2 认证模块

> 对应前端: `src/stores/auth.ts`、`src/api/model/userInfoModel.ts`

#### POST `/auth/register` — 用户注册

**请求体**:

```json
{
  "name": "陈佳欣",
  "email": "user@example.com",
  "password": "SecureP@ssw0rd"
}
```

**响应** (`201`):

```json
{
  "code": 201,
  "message": "注册成功",
  "data": {
    "id": "1",
    "name": "陈佳欣",
    "firstName": "陈",
    "lastName": "佳欣",
    "email": "user@example.com",
    "avatar": null,
    "token": "eyJhbGciOiJIUzI1NiIs..."
  }
}
```

> **说明**: `firstName` / `lastName` 由后端根据 `name` 自动解析并返回，请求时无需传入。

| 字段 | 类型 | 必填 | 校验规则 |
|:-----|:-----|:-----|:---------|
| `name` | `string` | ✅ | 2-100 字符 |
| `email` | `string` | ✅ | 有效邮箱格式，全局唯一 |
| `password` | `string` | ✅ | 8-128 字符，至少含大小写字母和数字 |

---

#### POST `/auth/login` — 用户登录

**请求体**:

```json
{
  "email": "user@example.com",
  "password": "SecureP@ssw0rd"
}
```

**响应** (`200`):

```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "id": "1",
    "name": "陈佳欣",
    "firstName": "陈",
    "lastName": "佳欣",
    "email": "user@example.com",
    "avatar": "https://example.com/avatar.jpg",
    "token": "eyJhbGciOiJIUzI1NiIs..."
  }
}
```

> **注意**: 系统已移除 Refresh Token 机制，登录仅返回 `token`，无 `refreshToken`。

---

#### POST `/auth/logout` — 退出登录

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "退出成功",
  "data": null
}
```

---

#### GET `/auth/me` — 获取当前用户信息

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": "1",
    "name": "陈佳欣",
    "firstName": "陈",
    "lastName": "佳欣",
    "email": "user@example.com",
    "avatar": "https://example.com/avatar.jpg"
  }
}
```

> **前端映射**: 响应 `data` 字段直接对应 `UserInfo` 接口 (`src/api/model/userInfoModel.ts`)

---

#### PUT `/auth/me` — 更新当前用户信息

**请求头**: `Authorization: Bearer <JWT>`

**请求体**:

```json
{
  "name": "新用户名",
  "avatar": "https://example.com/new-avatar.jpg"
}
```

**响应** (`200`): 返回更新后的 `UserInfo` 对象（`firstName` / `lastName` 由后端根据更新后的 `name` 重新计算）。

> **注意**: 头像通过传入 URL 字符串更新，系统不再提供单独的头像上传接口。

---

### 3.3 模型管理模块

> 对应前端: `src/api/model/editModel.ts`、`src/mock/model.ts`

#### GET `/models` — 获取可用模型列表

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "Max",
      "description": "4K 输出 · 更快处理 · 推荐使用",
      "version": "2.0",
      "status": 1
    },
    {
      "id": 2,
      "name": "Pro",
      "description": "标准质量 · 生成速度较慢",
      "version": "1.5",
      "status": 1
    }
  ]
}
```

> **前端映射**: 响应 `data` 数组中的每个对象对应 `EditModel` 接口 (`src/api/model/editModel.ts`)。
> `endpoint_url` 字段不暴露给前端，仅后端内部使用。

---

### 3.4 检测任务模块

> 对应前端: `src/api/model/editTaskModel.ts`、`src/views/edit/`、`src/views/batch-edit/`

> **文件存储说明**: 所有上传图片在服务端自动转换为 **WebP** 格式，存储在 `@pictures` 目录下。URL 前缀为 `/pictures/...`。单图/批量的原始图片文件名使用 **UUID**，避免重复。

#### POST `/tasks/single` — 创建单图检测任务

**请求头**: `Authorization: Bearer <JWT>`
**Content-Type**: `multipart/form-data`

| 参数 | 类型 | 必填 | 说明 |
|:-----|:-----|:-----|:-----|
| `name` | `string` | ✅ | 任务名称 |
| `model` | `string` | ✅ | 模型名称（如 `Max`, `Pro`）|
| `opt_image` | `File` | ✅ | OPT 光学图像文件（JPG/PNG, ≤20MB） |
| `sar_image` | `File` | ✅ | SAR 图像文件（JPG/PNG, ≤20MB） |

**响应** (`201`):

```json
{
  "code": 201,
  "message": "任务创建成功",
  "data": {
    "id": 10001,
    "name": "Frieren",
    "taskType": "single",
    "model": "Max",
    "status": 0,
    "date": "2026/4/14 09:30:00",
    "image1": "/pictures/10001/opt/a3f7b2c1d4e5.webp",
    "image2": "/pictures/10001/sar/e8d9012f3a4b.webp",
    "result": "",
    "resultHeatmap": ""
  }
}
```

> **前端映射**: 响应 `data` 直接对应 `EditTask` 接口 (`src/api/model/editTaskModel.ts`)。
> **detail.name 生成规则**: 取 `opt_image` 文件名去除后缀作为 `task_detail.name`（如上传 `sample.png` → `name = sample`）。

---

#### POST `/tasks/batch` — 创建批量检测任务

**请求头**: `Authorization: Bearer <JWT>`
**Content-Type**: `multipart/form-data`

| 参数 | 类型 | 必填 | 说明 |
|:-----|:-----|:-----|:-----|
| `name` | `string` | ✅ | 任务名称 |
| `model` | `string` | ✅ | 模型名称 |
| `zip_file` | `File` | ✅ | ZIP 压缩包（内含 `A/` 和 `B/` 两个目录，≤500MB） |

**ZIP 文件结构要求**:

```text
upload.zip
├── A/                 # OPT 光学图像目录
│   ├── image_001.png
│   ├── image_002.png
│   └── ...
└── B/                 # SAR 图像目录
    ├── image_001.png  # 文件名与 A/ 目录一一对应
    ├── image_002.png
    └── ...
```

**响应** (`201`):

```json
{
  "code": 201,
  "message": "批量任务创建成功",
  "data": {
    "id": 10002,
    "name": "batch_inspection_20260414",
    "taskType": "batch",
    "model": "Max",
    "status": 0,
    "date": "2026/4/14 09:35:00",
    "count": 128,
    "details": []
  }
}
```

> **前端映射**: 响应 `data` 直接对应 `BatchEditTask` 接口 (`src/api/model/editTaskModel.ts`)。

---

#### GET `/tasks/:id` — 查询任务详情

**请求头**: `Authorization: Bearer <JWT>`

**路径参数**:

| 参数 | 类型 | 说明 |
|:-----|:-----|:-----|
| `id` | `number` | 任务 ID |

**响应** (`200`) — 单图任务:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10001,
    "name": "Frieren",
    "taskType": "single",
    "model": "Max",
    "status": 1,
    "date": "2026/4/14 09:30:00",
    "image1": "/pictures/10001/opt/a3f7b2c1d4e5.webp",
    "image2": "/pictures/10001/sar/e8d9012f3a4b.webp",
    "result": "/pictures/10001/result/sample.webp",
    "resultHeatmap": "/pictures/10001/heatmap/sample.webp"
  }
}
```

**响应** (`200`) — 批量任务:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10002,
    "name": "batch_inspection_20260414",
    "taskType": "batch",
    "model": "Max",
    "status": 1,
    "date": "2026/4/14 09:35:00",
    "count": 128,
    "details": [
      {
        "id": 1,
        "name": "image_001.png",
        "date": "2026/4/14 09:36:00",
        "image1": "/pictures/10002/A/7c4a8d3e.webp",
        "image2": "/pictures/10002/B/7c4a8d3e.webp",
        "result": "/pictures/10002/result/image_001.webp",
        "resultHeatmap": "/pictures/10002/heatmap/image_001.webp",
        "status": 2
      }
    ]
  }
}
```

---

#### GET `/tasks/:id/status` — 轮询任务状态

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10002,
    "status": 0,
    "processedCount": 64,
    "totalCount": 128,
    "progress": 50
  }
}
```

> **说明**: 前端在发起检测后，可通过此接口轮询任务进度。`progress` 为百分比（0-100）。
> 同时系统提供 WebSocket 实时推送（见 [3.8 WebSocket 实时推送](#38-websocket-实时推送)）。
> 对应前端 `batch-edit/index.vue` 中 `progress`、`processedCount` 的数据来源。

---

### 3.5 任务历史模块

> 对应前端: `src/views/task-history/`、`src/mock/taskHistoryData.ts`

#### GET `/tasks` — 查询任务历史列表

**请求头**: `Authorization: Bearer <JWT>`

**查询参数**:

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `page` | `number` | ❌ | `1` | 页码 |
| `pageSize` | `number` | ❌ | `20` | 每页条数 (max: 100) |
| `taskType` | `string` | ❌ | `all` | 过滤类型: `all` / `single` / `batch` |
| `status` | `number` | ❌ | — | 过滤任务状态: 0/1/2/3 |
| `keyword` | `string` | ❌ | — | 按任务名称模糊搜索 |
| `sortBy` | `string` | ❌ | `createdAt` | 排序字段 |
| `sortOrder` | `string` | ❌ | `desc` | 排序方向: `asc` / `desc` |

**响应** (`200`):

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "list": [
      {
        "id": 1,
        "name": "batch_inspection_20231027",
        "taskType": "batch",
        "date": "2023-10-27 14:30",
        "model": "Max-V2",
        "status": 1,
        "count": 128
      },
      {
        "id": 2,
        "name": "industrial_site_001",
        "taskType": "single",
        "date": "2023-10-26 12:05",
        "model": "Pro-X",
        "status": 1,
        "image1": "/pictures/2/opt/a1b2c3d4.webp",
        "image2": "/pictures/2/sar/e5f6g7h8.webp",
        "result": "/pictures/2/result/industrial_site_001.webp",
        "resultHeatmap": "/pictures/2/heatmap/industrial_site_001.webp"
      }
    ],
    "pagination": {
      "page": 1,
      "pageSize": 20,
      "total": 6,
      "totalPages": 1
    }
  }
}
```

> **前端映射**: `data.list` 数组元素为 `EditTask | BatchEditTask` 联合类型。
> 对应 `task-history/index.vue` 中 `currentTab` 筛选逻辑 → 映射为 `taskType` 查询参数。

---

#### DELETE `/tasks/:id` — 删除任务

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "任务删除成功",
  "data": null
}
```

---

### 3.6 文件管理模块

> 对应前端: `src/utils/download.ts`

#### GET `/tasks/:id/download` — 下载单任务检测结果

**请求头**: `Authorization: Bearer <JWT>`

**查询参数**:

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `type` | `string` | ❌ | `result` | `result` = 变化检测图, `heatmap` = 热力图, `all` = 全部打包为 ZIP |

**响应**: 直接返回文件流

| 条件 | Content-Type | 说明 |
|:-----|:------------|:-----|
| `type=result` 或 `type=heatmap` | `image/webp` | 直接返回 WebP 图片文件 |
| `type=all` | `application/octet-stream` | 返回包含 result + heatmap 的 ZIP |

---

#### GET `/tasks/:id/download/batch` — 下载批量任务结果（ZIP）

**请求头**: `Authorization: Bearer <JWT>`

**响应**: `Content-Type: application/octet-stream`

返回 ZIP 文件，内部结构为：

```text
batch_inspection_20231027.zip
├── result/
│   ├── image_001.webp
│   ├── image_002.webp
│   └── ...
└── resultHeatmap/
    ├── image_001_heatmap.webp
    ├── image_002_heatmap.webp
    └── ...
```

> **前端映射**: 对应 `src/utils/download.ts` 中 `handleBatchDownload` 的下载目录结构。

---

### 3.7 开放 API 模块

> 对应前端: `src/views/api/index.vue`、`src/views/api/index.ts`
> 认证方式: `X-Api-Key` Header（区别于 Web 端 JWT 认证）

#### POST `/drawRoi` — 变化检测推理（开放 API）

**请求头**: `X-Api-Key: sk-drawroi-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
**Content-Type**: `multipart/form-data`

| 参数 | 类型 | 必填 | 说明 |
|:-----|:-----|:-----|:-----|
| `opt_image` | `File` | ✅ | OPT 光学遥感图像 |
| `sar_image` | `File` | ✅ | SAR 雷达遥感图像 |
| `model` | `string` | ❌ | 模型名称，默认 `Max` |

**成功响应** (`200`):

- **Content-Type**: `image/png`
- **Body**: 二进制图像数据（变化检测结果图）

> **当前状态**: 该接口为占位实现，验证 API Key 后返回空字节数组。实际推理逻辑待接入模型端点。

**错误响应** (`401`):

```json
{
  "code": 401,
  "message": "Invalid API key",
  "data": null
}
```

**调用示例**:

```bash
curl -X POST http://localhost:8080/drawRoi \
  -H 'X-Api-Key: sk-drawroi-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx' \
  -F 'opt_image=@/path/to/optical.jpg' \
  -F 'sar_image=@/path/to/sar.jpg' \
  -o result.png
```

```python
import requests

response = requests.post(
  'http://localhost:8080/drawRoi',
  headers={'X-Api-Key': 'sk-drawroi-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'},
  files={
    'opt_image': open('optical.jpg', 'rb'),
    'sar_image': open('sar.jpg', 'rb')
  }
)

if response.status_code == 200:
  with open('result.png', 'wb') as f:
    f.write(response.content)
```

---

#### API Key 管理接口

##### POST `/api-keys` — 创建 API Key

**请求头**: `Authorization: Bearer <JWT>`

**请求体**:

```json
{
  "name": "production-key"
}
```

**响应** (`201`):

```json
{
  "code": 201,
  "message": "API Key 创建成功",
  "data": {
    "id": 1,
    "name": "production-key",
    "keyValue": "sk-drawroi-a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
    "createdAt": "2026-04-14T09:30:00Z",
    "expiresAt": null,
    "status": 1
  }
}
```

> ⚠️ `keyValue` 仅在创建时返回完整值，后续查询仅返回脱敏值（如 `sk-drawroi-****o5p6`）。

---

##### GET `/api-keys` — 查询用户的 API Key 列表

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "production-key",
      "keyValue": "sk-drawroi-****o5p6",
      "createdAt": "2026-04-14T09:30:00Z",
      "expiresAt": null,
      "status": 1
    }
  ]
}
```

---

##### DELETE `/api-keys/:id` — 删除 API Key

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "API Key 删除成功",
  "data": null
}
```

---

### 3.8 WebSocket 实时推送

> 对应前端: 任务进度实时更新，替代或补充轮询接口 `/tasks/:id/status`

#### 连接地址

```
ws://localhost:8080/ws/tasks?userId={userId}
```

#### 连接说明

| 项目 | 说明 |
|:-----|:-----|
| **协议** | WebSocket |
| **路径** | `/ws/tasks` |
| **查询参数** | `userId` — 当前登录用户的 ID |
| **认证** | 无需额外认证（通过 `userId` 参数关联会话） |

#### 服务端推送消息格式

任务进度更新时，服务端主动向客户端推送 JSON 消息：

```json
{
  "taskId": 10002,
  "total": 128,
  "processed": 64,
  "status": "processing"
}
```

| 字段 | 类型 | 说明 |
|:-----|:-----|:-----|
| `taskId` | `number` | 任务 ID |
| `total` | `number` | 总图像对数 |
| `processed` | `number` | 已处理数 |
| `status` | `string` | 任务状态：`pending` / `processing` / `completed` / `failed` |

#### 客户端心跳

客户端可发送任意文本消息，服务端会回复心跳响应：

```json
{"type": "pong"}
```

---

## 4. 前端数据模型映射

下表展示了前端 TypeScript 接口与后端 API 响应/数据库表的对应关系：

| 前端接口 | 文件路径 | 对应 API | 对应数据库表 |
|:---------|:---------|:---------|:-------------|
| `UserInfo` | `api/model/userInfoModel.ts` | `GET /auth/me` | `user` |
| `EditModel` | `api/model/editModel.ts` | `GET /models` | `model` |
| `BaseRecord` | `api/model/editTaskModel.ts` | `GET /tasks/:id` (detail) | `task_detail` |
| `EditTask` | `api/model/editTaskModel.ts` | `POST /tasks/single`, `GET /tasks/:id` | `task` + `task_detail` |
| `BatchEditTask` | `api/model/editTaskModel.ts` | `POST /tasks/batch`, `GET /tasks/:id` | `task` + `task_detail[]` |
| `FilePair` | `api/model/batchEditModel.ts` | `POST /tasks/batch` (请求体) | — (仅前端上传用) |

### 字段映射详细表

#### `UserInfo` → `user` 表

| 前端字段 | 类型 | 数据库列 | 说明 |
|:---------|:-----|:--------|:-----|
| `id` | `string` | `user.id` | 主键（前端为 string 以兼容大数） |
| `name` | `string` | `user.name` | 用户名 |
| `firstName` | `string` | `user.first_name` | 名，由后端根据 `name` 自动计算 |
| `lastName` | `string` | `user.last_name` | 姓，由后端根据 `name` 自动计算 |
| `email` | `string?` | `user.email` | 邮箱 |
| `avatar` | `string?` | `user.avatar_url` | 头像链接（URL 字符串，通过 `PUT /auth/me` 更新） |

#### `EditTask` → `task` + `task_detail` 表

| 前端字段 | 类型 | 数据库映射 | 说明 |
|:---------|:-----|:----------|:-----|
| `id` | `number` | `task.id` | 任务主键 |
| `name` | `string` | `task.name` | 任务名称 |
| `taskType` | `'single'` | `task.task_type` | 固定为 `single` |
| `date` | `string` | `task.created_at` | 格式化后的创建时间 |
| `model` | `string` | `model.name` (via `task.model_id`) | 模型名称（需 JOIN） |
| `status` | `number` | `task_detail.status` | 0=进行中, 1=已完成, 3=失败 |
| `image1` | `string` | `task_detail.opt_image_url` | OPT 图像 URL（`/pictures/...`） |
| `image2` | `string` | `task_detail.sar_image_url` | SAR 图像 URL（`/pictures/...`） |
| `result` | `string` | `task_detail.result_url` | 结果图 URL（`/pictures/...`） |
| `resultHeatmap` | `string` | `task_detail.result_heatmap_url` | 热力图 URL（`/pictures/...`） |

#### `BatchEditTask` → `task` + `task_detail[]` 表

| 前端字段 | 类型 | 数据库映射 | 说明 |
|:---------|:-----|:----------|:-----|
| `id` | `number` | `task.id` | 任务主键 |
| `name` | `string` | `task.name` | 任务名称 |
| `taskType` | `'batch'` | `task.task_type` | 固定为 `batch` |
| `date` | `string` | `task.created_at` | 格式化后的创建时间 |
| `model` | `string` | `model.name` (via `task.model_id`) | 模型名称 |
| `count` | `number` | `task.total_count` | 总图像对数 |
| `status` | `number` | `task.status` | 任务整体状态 |
| `details` | `BaseRecord[]?` | `task_detail[]` | 各图像对的详细结果 |

> **状态码映射注意**: 前端使用 `0=进行中, 1=已完成, 3=失败` 状态，后端使用 `0=待处理, 1=处理中, 2=已完成, 3=失败` 详细状态。后端返回时需做转换：`{0,1} → 0 (进行中)`，`{2} → 1 (已完成)`，`{3} → 3 (失败)`。
