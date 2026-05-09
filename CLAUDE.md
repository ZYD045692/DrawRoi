# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

DrawROI — 遥感影像变化检测全栈平台。支持光学（OPT）与合成孔径雷达（SAR）双时相影像的 AI 协同变化检测。前后端分离 + 模型微服务独立部署的三层架构。

## Architecture

```
renderer/ (Vue 3, :5173)    rendererAdmin/ (Vue 3, :5174)
         \                      /
          \   REST + WebSocket  /
           └──────┬───────────┘
                  │
       backend/ — Spring Boot 4.0.3 WebFlux (:8080)
          |  JWT (user/admin dual auth) + JPA + MySQL 8.0
          |
          |  HTTP multipart (WebClient)
          |
       model/api.py — Flask + PyTorch (:5000)
          BIT / DSIFN / FC-EF / HAFF / DTCDSCN
```

### Startup Order

1. MySQL 8.0 (:3306)
2. `model/api.py` (:5000) — Flask + PyTorch
3. `backend/` (:8080) — Spring Boot WebFlux + JPA
4. `renderer/` (:5173) + `rendererAdmin/` (:5174) — Vue 3

## Directories

| Directory | Purpose |
|-----------|---------|
| `renderer/` | 用户前端 Vue 3 + TypeScript + Vite 7 + Element Plus + Pinia |
| `rendererAdmin/` | 管理前端 Vue 3 + Element Plus + ECharts (admin dashboard) |
| `backend/` | Spring Boot 4.0.3 WebFlux + JPA + JWT + WebSocket |
| `model/` | PyTorch 2.7 + Flask 3 推理服务 + 训练系统 |
| `paper/` | 毕业设计说明书生成工具链 (python-docx) |
| `scripts/` | 启动/部署脚本 |
| `dist/` | 构建产物 |
| `data/` | 数据集 (gitignored) |

## Backend Structure (`backend/src/main/java/com/`)

- `controller/` — 7 controllers: Admin, ApiKey, Auth, Inference, Model, OpenApi, Task
- `service/` — 9 services: UserService, TaskService, InferenceService, FileService, AdminService, ApiKeyService, ModelService, TaskProgressPublisher, TaskSimulator
- `entity/` — 7 JPA entities: User, AdminUser, Task, TaskDetail, TaskDetailMark, Model, ApiKey (+ vo/)
- `config/` — AppConfig, WebFluxConfig
- `ws/` — TaskProgressWebSocketHandler (WebSocket for task progress push)
- `dao/` — JPA repositories
- `filter/` + `interceptor/` — JWT auth filter, request interceptors
- `utils/` — Utilities (JWT, file handling, etc.)
- `exception/` — Global exception handling
- `annotation/` + `resolver/` — Custom annotations and argument resolvers
- `handler/` — Web exception handlers

### Key Backend Patterns

- **Unified response**: `{ code, message, data }` via WebFlux `Mono`
- **Pagination**: `{ records, total, page, pageSize }` format
- **JWT dual system**: user token has `role=user`, admin token has `role=admin`; `/admin/*` routes restricted to admin role
- **Async model inference**: `InferenceService` uses `WebClient` to call Flask asynchronously
- **WebSocket push**: Task progress updates pushed via `/ws/tasks/{taskId}`
- **API doc**: Swagger UI at `/swagger-ui.html` (springdoc-openapi-webflux-ui)
- **DB**: `spring.jpa.hibernate.ddl-auto: update` — schema auto-managed, no manual migration needed
- **DB config**: `application-dev.yml` (dev) / `application-prod.yml` (prod) / environment variables (DB_URL, DB_USER, DB_PASSWORD, JWT_SECRET, MODEL_ENDPOINT_URL)

## Frontend Structure

### `renderer/` — 用户前端

Pages: `/` (home), `/edit` (single image detection), `/batch-edit` (batch ZIP detection), `/task-history`, `/api` (API docs)

Tech: Vue 3.5 + TypeScript 5.9 + Vite 7 + Element Plus 2.13 + Pinia 3 + Vue Router 5 + Axios 1.13 + vue-i18n 9 + JSZip

### `rendererAdmin/` — 管理前端

Pages: `/login`, `/` (dashboard), `/users`, `/tasks`, `/task/:id`, `/review`, `/marks`, `/models`

Tech: Same as renderer + ECharts 6 + Hash routing (no Nginx fallback needed)

### Frontend Patterns

- `stores/` — Pinia stores
- `router/` — Vue Router config
- `api/` — Axios request layer (`api/service/` for endpoints, `api/model/` for types)
- `i18n/` — vue-i18n translations (zh/en)
- `components/` — Reusable components
- `utils/` — Shared utilities
- `views/` — Page components
- `mock/` — Mock data (renderer only)

## Model Service (`model/`)

### Inference API (Flask, `api.py`)

- Endpoint: `POST /predict` — single image pair (OPT + SAR)
- Endpoint: `POST /predict_batch` — ZIP batch processing
- Models directory: `model/models/` (BIT_CD.py, DSIFN.py, FC_EF.py, HAFF.py, DTCDSCN.py)
- Weights directory: `model/predict_weights/{model_name}/config.yaml + best.pt`
- Input preprocessing: Resize(256×256) → ToTensor → Normalize(0.5, 0.5)
- Output: binary mask + Jet heatmap

### Training System

- Entry: `python train.py --config train_config/{model}.yaml`
- Configs: `model/train_config/*.yaml` — one per model architecture
- Optimizers: AdamW / Adam / SGD / RAdam
- Schedulers: CosineAnnealing / CosineWarmRestarts / StepLR / ReduceLROnPlateau / Poly
- Loss: `Bce_DiceLoss` (BCE + Dice joint loss)
- Early stopping + TensorBoard visualization
- Auto versioning: `weights/model_1/` → `model_2/` → ...
- `workflow.py` — multi-model batch comparison experiments
- Utils in `model/utils/`: dataloader, dataset, losses, lr_strategy, metric_tool, scheduler, tools, transformer

## Common Commands

### Start Development (Windows)

```powershell
# One-click: 4 service windows
.\start-all.bat

# Or npm (same effect)
npm run dev

# Or manually:
cd model && .venv\Scripts\python.exe api.py           # :5000
cd backend && .\mvnw.cmd spring-boot:run               # :8080 (dev profile)
cd renderer && npm run dev                              # :5173
cd rendererAdmin && npm run dev                         # :5174
```

### Install Dependencies

```powershell
npm run install:all                     # Both renderers
cd backend && .\mvnw.cmd install        # Backend Maven deps
cd model && uv pip install -e .         # Python + PyTorch
```

### Build for Production

```powershell
npm run build:prd                       # All 3 modules → dist/
```

### Frontend Lint/TypeCheck

```powershell
cd renderer
npm run lint                            # oxlint + eslint --fix
npm run format                          # prettier
npm run type-check                      # vue-tsc --build
```

### Model Training

```powershell
cd model
python train.py --config train_config/BIT.yaml
```

### External Inference API (no JWT, API Key auth)

```powershell
# Single image
curl -X POST http://localhost:8080/drawRoi \
  -H "Api-Key: sk-drawroi-..." \
  -F "opt_image=@before.png" \
  -F "sar_image=@after.png" \
  -F "model=BIT"

# Batch ZIP
curl -X POST http://localhost:8080/drawRoi \
  -H "Api-Key: sk-drawroi-..." \
  -F "zip_file=@images.zip" \
  -F "model=BIT" --output results.zip
```

## Key Config Files

| File | Purpose |
|------|---------|
| `backend/src/main/resources/application.yml` | Main config (JWT, upload limits, Spring settings) |
| `backend/src/main/resources/application-dev.yml` | Dev DB connection (root/123456) |
| `backend/src/main/resources/application-prod.yml` | Prod config (env var based) |
| `renderer/.env.development` | Dev API base URL |
| `renderer/.env.production` | Prod API base URL |
| `nginx.conf` | Production reverse proxy + SSL |
| `start-all.bat` | Dev startup script (Windows) |
