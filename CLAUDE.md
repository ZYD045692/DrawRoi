# CLAUDE.md

本文件指导 Claude Code 在此代码库中工作。

## 规则

- 禁止主动向用户建议 git 相关操作（commit、push、branch 等），除非用户明确要求。
- 重大功能更新时同步修改对应模块的 README 文件。
- `dist/` 为前端构建产物目录，仅供部署使用，不参与开发修改，无需关注。
- 生成 SVG 文件后，自动调用 `paper/rsvg/rsvg-convert.exe` 转换为同名 PNG。
- 除非用户主动询问，否则不讨论 `.gitignore` 相关话题。
- git 命令必须在仓库根目录（`d:\Desktop\drawRoi`）下执行，勿在子目录中执行。

## 项目简介

DrawROI — 遥感影像变化检测全栈平台。支持光学（OPT）与合成孔径雷达（SAR）双时相影像的 AI 协同变化检测。前后端分离 + 模型微服务独立部署的三层架构。

## 目录说明

| 目录 | 用途 |
|------|------|
| `renderer/` | 用户前端 Vue 3 + TypeScript + Vite 7 + Element Plus + Pinia |
| `rendererAdmin/` | 管理前端 Vue 3 + Element Plus + ECharts |
| `backend/` | Spring Boot 4.0.3 WebFlux + JPA + JWT + WebSocket |
| `model/` | PyTorch 2.7 + Flask 3 推理服务 + 训练系统 |
| `paper/` | 毕业设计说明书 Word 生成工具链 |
| `paper/rsvg/` | SVG→PNG 转换工具 (`rsvg-convert.exe`) |
| `paper/scripts/` | ER 图生成、调试/测试脚本 |
| `paper/tmp/` | 临时文件 |
| `scripts/` | 启动/部署脚本 |
| `dist/` | 构建产物 |
| `data/` | 数据集 (gitignored) |
| `conf/nginx/` | Nginx 生产配置文件 |
| `docker-compose.yml` | Docker 生产编排 |
| `DEPLOY.md` | 生产部署指南 |

## 后端结构

详情见 [backend/README.md](backend/README.md)。

### 后端关键约定

- **统一响应格式**: `{ code, message, data }` via WebFlux `Mono`
- **分页格式**: `{ records, total, page, pageSize }`
- **JWT 双体系**: 用户 token 带 `role=user`，管理员带 `role=admin`；`/admin/*` 路由限制 admin 角色
- **异步推理**: `InferenceService` 用 `WebClient` 异步调用 Flask
- **WebSocket 推送**: 任务进度通过 `/ws/tasks/{taskId}` 推送
- **API 文档**: Swagger UI at `/swagger-ui.html`
- **数据库**: `spring.jpa.hibernate.ddl-auto: update` 自动管理表结构
- **数据库配置**: `application-dev.yml`（开发）/ `application-prod.yml`（生产）/ 环境变量

## 前端结构

- 用户端：详情见 [renderer/README.md](renderer/README.md)
- 管理端：详情见 [rendererAdmin/README.md](rendererAdmin/README.md)

## 模型服务

详情见 [model/README.md](model/README.md)。

## 论文工具链

详情见 [paper/utils/README.md](paper/utils/README.md)。

## 常用命令

详情见 [README.md](README.md)。

## 部署

详情见 [DEPLOY.md](DEPLOY.md)。生产环境使用 docker-compose 编排（MySQL + Python + Backend + Nginx），Nginx 反向代理 + SSL 终结，GPU 推理服务需独立部署。

## 关键配置文件

| 文件 | 用途 |
|------|------|
| `backend/src/main/resources/application.yml` | 主配置 (JWT、上传限制、Spring) |
| `backend/src/main/resources/application-dev.yml` | 开发数据库连接 |
| `backend/src/main/resources/application-prod.yml` | 生产配置 (环境变量) |
| `renderer/.env.development` | 开发 API 地址 |
| `renderer/.env.production` | 生产 API 地址 |
| `conf/nginx/nginx.conf` | 生产反向代理 + SSL |
| `docker-compose.yml` | Docker 编排（MySQL + Python + Backend + Nginx） |
| `start-all.bat` | Windows 开发启动脚本 |
