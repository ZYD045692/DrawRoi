# DrawROI 数据库设计 & API 接口规范

> **版本**: v1.3.0
> **最后更新**: 2026-04-27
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
  - [3.3 管理员模块](#33-管理员模块)
  - [3.4 模型管理模块](#34-模型管理模块)
  - [3.5 检测任务模块](#35-检测任务模块)
  - [3.6 任务历史模块](#36-任务历史模块)
  - [3.7 文件管理模块](#37-文件管理模块)
  - [3.8 标记管理模块](#38-标记管理模块)
  - [3.9 开放 API 模块](#39-开放-api-模块)
  - [3.10 WebSocket 实时推送](#310-websocket-实时推送)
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
    ADMIN_USER ||--o{ TASK_DETAIL_MARK : "创建标记"
    TASK_DETAIL ||--o| TASK_DETAIL_MARK : "被标记"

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

    ADMIN_USER {
        bigint id PK "主键"
        varchar name "管理员名称"
        varchar email UK "邮箱（唯一）"
        varchar password_hash "密码哈希"
        varchar avatar_url "头像链接"
        tinyint enabled "状态 0:禁用 1:启用"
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

    TASK_DETAIL_MARK {
        bigint id PK "主键"
        bigint task_detail_id FK "被标记的明细"
        bigint task_id FK "所属任务"
        bigint marked_by FK "标记管理员"
        varchar remark "标记备注"
        timestamp created_at "创建时间"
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

#### 2.2.6 `admin_user` — 管理员用户表

| 列名 | 类型 | 约束 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `id` | `BIGINT` | `PK, AUTO_INCREMENT` | — | 主键 |
| `name` | `VARCHAR(100)` | `NOT NULL` | — | 管理员名称 |
| `email` | `VARCHAR(255)` | `NOT NULL, UNIQUE` | — | 邮箱（登录凭证） |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | — | BCrypt 加密密码 |
| `avatar_url` | `VARCHAR(500)` | `NULL` | `NULL` | 头像 URL |
| `enabled` | `TINYINT` | `NOT NULL` | `1` | 0=禁用, 1=启用 |
| `created_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP` | 创建时间 |
| `updated_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP ON UPDATE` | 更新时间 |

```sql
CREATE TABLE `admin_user` (
  `id`            BIGINT        NOT NULL AUTO_INCREMENT,
  `name`          VARCHAR(100)  NOT NULL,
  `email`         VARCHAR(255)  NOT NULL,
  `password_hash` VARCHAR(255)  NOT NULL,
  `avatar_url`    VARCHAR(500)  DEFAULT NULL,
  `enabled`       TINYINT       NOT NULL DEFAULT 1,
  `created_at`    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at`    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='管理员用户表';
```

---

#### 2.2.7 `task_detail_mark` — 任务明细标记表

记录管理员标记的错误推理结果。

| 列名 | 类型 | 约束 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `id` | `BIGINT` | `PK, AUTO_INCREMENT` | — | 主键 |
| `task_detail_id` | `BIGINT` | `FK → task_detail.id, NOT NULL, UNIQUE` | — | 被标记的任务明细 |
| `task_id` | `BIGINT` | `FK → task.id, NOT NULL` | — | 所属任务 |
| `marked_by` | `BIGINT` | `FK → admin_user.id, NOT NULL` | — | 标记管理员 |
| `remark` | `VARCHAR(500)` | `NULL` | `NULL` | 标记备注/说明 |
| `created_at` | `TIMESTAMP` | `NOT NULL` | `CURRENT_TIMESTAMP` | 标记时间 |

```sql
CREATE TABLE `task_detail_mark` (
  `id`              BIGINT       NOT NULL AUTO_INCREMENT,
  `task_detail_id`  BIGINT       NOT NULL,
  `task_id`         BIGINT       NOT NULL,
  `marked_by`       BIGINT       NOT NULL,
  `remark`          VARCHAR(500) DEFAULT NULL,
  `created_at`      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_task_detail_id` (`task_detail_id`),
  KEY `idx_task_id` (`task_id`),
  KEY `idx_marked_by` (`marked_by`),
  CONSTRAINT `fk_mark_detail` FOREIGN KEY (`task_detail_id`) REFERENCES `task_detail` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_mark_task` FOREIGN KEY (`task_id`) REFERENCES `task` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_mark_admin` FOREIGN KEY (`marked_by`) REFERENCES `admin_user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='任务明细标记表';
```

> **说明**: `isMarked` 不是 `task_detail` 表的字段，而是通过查询 `task_detail_mark` 表关联计算得出的 VO 字段。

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

### 3.3 管理员模块

> Base Path: `/admin`
> 认证方式: `Authorization: Bearer <JWT>`（管理员 token，role=`admin`）

#### POST `/admin/login` — 管理员登录

**请求体**:

```json
{
  "email": "admin@drawroi.top",
  "password": "admin123"
}
```

**响应** (`200`):

```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "id": "1",
    "name": "Admin",
    "email": "admin@drawroi.top",
    "token": "eyJhbGciOiJIUzI1NiIs..."
  }
}
```

> **注意**: 管理员 token 中包含 `role=admin` 声明，`/admin/*` 接口会校验该角色。

---

#### POST `/admin/logout` — 管理员退出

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

#### GET `/admin/users` — 获取用户列表

**请求头**: `Authorization: Bearer <JWT>`

**查询参数**:

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `page` | `number` | ❌ | `1` | 页码 |
| `pageSize` | `number` | ❌ | `20` | 每页条数 |
| `keyword` | `string` | ❌ | — | 按用户名/邮箱搜索 |
| `sortBy` | `string` | ❌ | `createdAt` | 排序字段 |
| `sortOrder` | `string` | ❌ | `desc` | 排序方向 |

**响应** (`200`): 分页返回用户列表，含任务数统计

---

#### GET `/admin/tasks` — 获取所有任务列表

**请求头**: `Authorization: Bearer <JWT>`

**查询参数**:

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `page` | `number` | ❌ | `1` | 页码 |
| `pageSize` | `number` | ❌ | `20` | 每页条数 |
| `userId` | `number` | ❌ | — | 按用户筛选 |
| `taskType` | `string` | ❌ | — | `single` / `batch` |
| `status` | `number` | ❌ | — | 0/1/2/3 |
| `keyword` | `string` | ❌ | — | 按任务名搜索 |
| `id` | `number` | ❌ | — | 按任务 ID 搜索 |
| `sortBy` | `string` | ❌ | `createdAt` | 排序字段 |
| `sortOrder` | `string` | ❌ | `desc` | 排序方向 |

**响应** (`200`): 分页返回所有用户任务

---

#### GET `/admin/tasks/{id}` — 获取任务详情

**响应** (`200`): 返回 `AdminTaskInfo` 对象

---

#### GET `/admin/tasks/{id}/details` — 获取任务明细列表

**响应** (`200`): 返回 `AdminTaskDetail[]`，含 `isMarked` 字段

---

#### DELETE `/admin/tasks/{id}` — 删除任务

**响应** (`200`): 删除成功

---

#### GET `/admin/tasks/{id}/download` — 下载单任务结果

**查询参数**:

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `type` | `string` | ❌ | `result` | `result` / `heatmap` / `all` |

**响应**: 文件流

---

#### GET `/admin/tasks/{id}/download/batch` — 下载批量任务结果

**响应**: ZIP 文件流

---

#### POST `/admin/tasks/download/batch` — 批量下载多个任务

**请求体**:

```json
{
  "taskIds": [1, 2, 3]
}
```

**响应**: ZIP 文件流

---

#### GET `/admin/stats` — 获取系统统计

**响应** (`200`):

```json
{
  "code": 200,
  "data": {
    "totalUsers": 100,
    "totalTasks": 500,
    "totalSingleTasks": 300,
    "totalBatchTasks": 200,
    "pendingTasks": 10,
    "processingTasks": 5,
    "completedTasks": 480,
    "failedTasks": 5
  }
}
```

---

### 3.4 模型管理模块

> 对应前端: `rendererAdmin/src/api/model/adminModel.ts`、`rendererAdmin/src/views/ModelsView.vue`

#### GET `/models` — 获取可用模型列表（用户端）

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
      "status": 1,
      "endpointUrl": "http://localhost:5000",
      "createdAt": "2026-04-20 10:00:00",
      "updatedAt": "2026-04-25 15:30:00"
    },
    {
      "id": 2,
      "name": "Pro",
      "description": "标准质量 · 生成速度较慢",
      "version": "1.5",
      "status": 1,
      "endpointUrl": "http://localhost:5000",
      "createdAt": "2026-04-21 09:00:00",
      "updatedAt": "2026-04-21 09:00:00"
    }
  ]
}
```

> **前端映射**: 响应 `data` 数组中的每个对象对应 `EditModel` / `AdminModelInfo` 接口。
> 管理员端模型管理在 [3.3 管理员模块](#33-管理员模块) 中单独提供完整的 CRUD 接口。

**`EditModel` 字段说明**:

| 字段 | 类型 | 说明 |
|:-----|:-----|:-----|
| `id` | `number` | 模型 ID |
| `name` | `string` | 模型名称（唯一） |
| `description` | `string?` | 模型描述 |
| `version` | `string` | 版本号 |
| `status` | `number` | `0`=下线，`1`=在线 |
| `endpointUrl` | `string` | 推理服务端点 URL（管理员端可见） |
| `createdAt` | `string` | 创建时间（格式 `yyyy-MM-dd HH:mm:ss`） |
| `updatedAt` | `string` | 更新时间（格式 `yyyy-MM-dd HH:mm:ss`） |

---

### 3.5 检测任务模块

> 对应前端: `src/api/model/editTaskModel.ts`、`src/views/edit/`、`src/views/batch-edit/`

> **文件存储说明**: 所有上传图片在服务端自动转换为 **WebP** 格式，按类型平铺存储在 `pictures/opt/`、`pictures/sar/`、`pictures/result/`、`pictures/heatmap/` 目录下。URL 格式为 `/pictures/{type}/{uuid}.webp`，不含 taskId。文件名使用 **UUID**，不会冲突。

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
    "image1": "/pictures/opt/a3f7b2c1d4e5.webp",
    "image2": "/pictures/sar/e8d9012f3a4b.webp",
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
    "image1": "/pictures/opt/a3f7b2c1d4e5.webp",
    "image2": "/pictures/sar/e8d9012f3a4b.webp",
    "result": "/pictures/result/sample.webp",
    "resultHeatmap": "/pictures/heatmap/sample.webp"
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
        "image1": "/pictures/opt/7c4a8d3e.webp",
        "image2": "/pictures/sar/7c4a8d3e.webp",
        "result": "/pictures/result/image_001.webp",
        "resultHeatmap": "/pictures/heatmap/image_001.webp",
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

### 3.6 任务历史模块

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
        "image1": "/pictures/opt/a1b2c3d4.webp",
        "image2": "/pictures/sar/e5f6g7h8.webp",
        "result": "/pictures/result/industrial_site_001.webp",
        "resultHeatmap": "/pictures/heatmap/industrial_site_001.webp"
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

### 3.7 文件管理模块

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

### 3.8 标记管理模块

> 对应前端: `src/views/ReviewView.vue`、`src/views/MarksView.vue`

#### POST `/admin/tasks/{taskId}/details/{detailId}/mark` — 标记错误结果

**请求头**: `Authorization: Bearer <JWT>`

**请求体**:

```json
{
  "remark": "检测结果明显错误，建筑物未被识别"
}
```

**响应** (`200`):

```json
{
  "code": 200,
  "message": "标记成功",
  "data": null
}
```

> **说明**: 同一 `detailId` 只能被标记一次。重复标记会更新备注。

---

#### DELETE `/admin/tasks/{taskId}/details/{detailId}/mark` — 取消标记

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "取消标记成功",
  "data": null
}
```

---

#### GET `/admin/tasks/{taskId}/marks` — 获取任务的标记列表

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`): 返回该任务下所有被标记的 `AdminTaskDetail[]`

---

#### GET `/admin/marks` — 获取所有标记记录

**请求头**: `Authorization: Bearer <JWT>`

**响应** (`200`):

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "markId": 1,
      "detailId": 100,
      "taskId": 10,
      "taskName": "batch_inspection_20260414",
      "userName": "张三",
      "detailName": "image_001",
      "optImageUrl": "/pictures/opt/image_001.webp",
      "sarImageUrl": "/pictures/sar/image_001.webp",
      "resultUrl": "/pictures/result/image_001.webp",
      "resultHeatmapUrl": "/pictures/heatmap/image_001.webp",
      "remark": "检测结果有误",
      "createdAt": "2026-04-25 14:30:00"
    }
  ]
}
```

---

#### GET `/admin/models` — 获取模型列表（管理员）

**请求头**: `Authorization: Bearer <JWT>`

**查询参数**:

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|:-----|:-----|:-----|:------|:-----|
| `page` | `number` | ❌ | `1` | 页码 |
| `pageSize` | `number` | ❌ | `20` | 每页条数 |
| `keyword` | `string` | ❌ | — | 按模型名称模糊搜索 |
| `sortBy` | `string` | ❌ | `createdAt` | 排序字段 |
| `sortOrder` | `string` | ❌ | `desc` | 排序方向 |

**响应** (`200`): 分页返回所有模型（含下线模型），字段见 `EditModel`

---

#### POST `/admin/models` — 创建模型

**请求头**: `Authorization: Bearer <JWT>`

**请求体**:

```json
{
  "name": "BIT-v2",
  "description": "基于 BIT 架构的变化检测模型",
  "version": "2.0",
  "status": 1,
  "endpointUrl": "http://localhost:5000"
}
```

| 字段 | 类型 | 必填 | 说明 |
|:-----|:-----|:-----|:-----|
| `name` | `string` | ✅ | 模型名称，全局唯一，1-50 字符 |
| `description` | `string` | ❌ | 模型描述，最多 255 字符 |
| `version` | `string` | ✅ | 版本号，如 `1.0`、`2.0` |
| `status` | `number` | ✅ | `0`=禁用，`1`=启用 |
| `endpointUrl` | `string` | ✅ | 推理服务端点 URL |

**响应** (`201`): 返回创建的模型信息

---

#### PUT `/admin/models/{id}` — 更新模型

**请求头**: `Authorization: Bearer <JWT>`

**路径参数**:

| 参数 | 类型 | 说明 |
|:-----|:-----|:-----|
| `id` | `number` | 模型 ID |

**请求体**: 同 `POST /admin/models`

**响应** (`200`): 返回更新后的模型信息

> **说明**: 若修改 `name`，新名称不能与其他模型重复。

---

#### DELETE `/admin/models/{id}` — 删除模型

**请求头**: `Authorization: Bearer <JWT>`

**路径参数**:

| 参数 | 类型 | 说明 |
|:-----|:-----|:-----|
| `id` | `number` | 模型 ID |

**响应** (`200`): 删除成功

> **注意**: 若该模型已被任务引用，可能因外键约束导致删除失败。

---

#### POST `/admin/marks/download` — 下载标记的错误结果

**请求头**: `Authorization: Bearer <JWT>`

**请求体**:

```json
{
  "detailIds": [100, 101, 102]
}
```

**响应**: ZIP 文件流，包含每个标记项的 result 和 heatmap

---

### 3.9 开放 API 模块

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

### 3.10 WebSocket 实时推送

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
| `AdminModelInfo` | `api/model/adminModel.ts` | `GET /admin/models` | `model` |
| `BaseRecord` | `api/model/editTaskModel.ts` | `GET /tasks/:id` (detail) | `task_detail` |
| `EditTask` | `api/model/editTaskModel.ts` | `POST /tasks/single`, `GET /tasks/:id` | `task` + `task_detail` |
| `BatchEditTask` | `api/model/editTaskModel.ts` | `POST /tasks/batch`, `GET /tasks/:id` | `task` + `task_detail[]` |
| `FilePair` | `api/model/batchEditModel.ts` | `POST /tasks/batch` (请求体) | — (仅前端上传用) |
| `AdminUserInfo` | `controller/AdminController.java` | `GET /admin/users` | `user` |
| `AdminTaskInfo` | `controller/AdminController.java` | `GET /admin/tasks` | `task` + `user` + `model` |
| `AdminTaskDetail` | `controller/AdminController.java` | `GET /admin/tasks/:id/details` | `task_detail` + `task_detail_mark` |
| `MarkedItemVo` | `controller/AdminController.java` | `GET /admin/marks` | `task_detail_mark` + `task_detail` + `task` + `user` |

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

#### `AdminTaskDetail` → `task_detail` + `task_detail_mark` 表

| 前端字段 | 类型 | 数据库映射 | 说明 |
|:---------|:-----|:----------|:-----|
| `id` | `number` | `task_detail.id` | 明细主键 |
| `taskId` | `number` | `task_detail.task_id` | 所属任务 ID |
| `name` | `string` | `task_detail.name` | 图像对名称 |
| `optImageUrl` | `string` | `task_detail.opt_image_url` | OPT 图像 URL |
| `sarImageUrl` | `string` | `task_detail.sar_image_url` | SAR 图像 URL |
| `resultUrl` | `string` | `task_detail.result_url` | 结果图 URL |
| `resultHeatmapUrl` | `string` | `task_detail.result_heatmap_url` | 热力图 URL |
| `status` | `number` | `task_detail.status` | 处理状态 |
| `isMarked` | `boolean` | `task_detail_mark.id` (EXISTS) | 是否被标记，通过关联 `task_detail_mark` 表计算 |

> **状态码映射注意**: 前端使用 `0=进行中, 1=已完成, 3=失败` 状态，后端使用 `0=待处理, 1=处理中, 2=已完成, 3=失败` 详细状态。后端返回时需做转换：`{0,1} → 0 (进行中)`，`{2} → 1 (已完成)`，`{3} → 3 (失败)`。
