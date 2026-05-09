# rendererAdmin — 管理员前端

drawRoi 面向系统管理员的后台管理 Web 应用，提供仪表盘、用户管理、任务审查、标记管理、模型配置与管理团队管理。

---

## 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 框架 | Vue 3 (Composition API + `<script setup>`) | 3.5 |
| 语言 | TypeScript | 5.9 |
| 构建 | Vite | 7 |
| UI 库 | Element Plus | 2.13 |
| 图表 | ECharts + vue-echarts | 6 + 8 |
| 状态管理 | Pinia | 3 |
| 路由 | Vue Router (Hash 模式 + 登录守卫) | 5 |
| HTTP | Axios | 1.13 |
| 图处理 | JSZip | 3.10 |
| 自动化导入 | unplugin-auto-import + unplugin-vue-components | — |

## 路由与页面

```mermaid
flowchart TB
    Login["/login<br/>管理员登录"]

    subgraph authed [登录后 · 带侧边栏布局]
        Dashboard["/ (仪表盘)<br/>统计卡片 + ECharts 图表"]
        Users["/users (用户管理)<br/>用户列表、搜索、任务数"]
        Tasks["/tasks (任务管理)<br/>全平台任务、筛选、下载、删除"]
        TaskDetail["/task/:id (任务详情)<br/>四图预览 + 标记切换"]
        Review["/review (审查)<br/>标记错误推理结果"]
        Marks["/marks (标记管理)<br/>标记列表、缩略图、批量下载"]
        Models["/models (模型管理)<br/>CRUD、启用/禁用、地址配置"]
        Admins["/admins (管理员管理)<br/>仅 superadmin 可见"]
    end

    Login -->|登录成功| Dashboard
    Dashboard --> Users
    Dashboard --> Tasks
    Tasks --> TaskDetail
    Dashboard --> Review
    Dashboard --> Marks
    Dashboard --> Models
    Dashboard --> Admins
```

**路由守卫**：未登录自动跳转 `/login`；已登录访问 `/login` 自动跳转 `/`。

## 鉴权体系

```
管理员登录 → JWT (role=admin, 独立于用户认证)
    → 存储在 Pinia (adminAuth store) + localStorage
    → Axios 拦截器自动附加 Bearer token
    → 后端 JwtAuthenticationFilter 校验 /admin/* 路由
    
超级管理员 (superadmin):
    → role 字段值为 1
    → 独享 /admins 页面和新建/删除管理员权限
    → role=0 的普通管理员不可见该页面
```

## 目录结构

```
rendererAdmin/
├── src/
│   ├── App.vue                        # 根组件：侧边栏 + 路由出口
│   ├── main.ts                        # 入口：挂载 Pinia、Router
│   ├── router/index.ts                # 9 条路由，Hash 模式，守卫逻辑
│   ├── stores/adminAuth.ts            # 管理员认证状态（JWT，独立 store）
│   ├── api/
│   │   ├── service.ts                 # 后端管理 API 全部调用（统一导出）
│   │   └── model/adminModel.ts        # TS 类型定义
│   ├── utils/
│   │   ├── request.ts                 # Axios 实例 + 拦截器（自动加 token）
│   │   ├── message.ts                 # ElMessage 封装 + 3 秒去重
│   │   ├── image.ts                   # 图片 URL 前缀解析
│   │   └── pages.ts                   # 页面标题配置（侧边栏用）
│   ├── views/
│   │   ├── login/index.vue            # 管理员登录页
│   │   ├── dashboard/index.vue        # 仪表盘（统计卡片 + ECharts 图表）
│   │   ├── users/index.vue            # 用户管理（列表、搜索）
│   │   ├── tasks/index.vue            # 任务管理（搜索、过滤、下载、删除）
│   │   ├── task-detail/index.vue      # 任务详情（四图预览 OPT/SAR/结果/热力图）
│   │   ├── review/index.vue           # 任务审查（标记错误结果）
│   │   ├── marks/index.vue            # 标记管理（筛选、缩略图、批量下载 ZIP）
│   │   ├── models/index.vue           # 模型管理（增删改查、启用禁用、推理地址）
│   │   └── admins/index.vue           # 管理员管理（仅 superadmin 可见操作）
│   └── components/
│       └── Sidebar.vue                # 侧边栏导航（根据角色动态显示菜单项）
├── index.html
├── vite.config.ts
├── package.json
├── tsconfig.json
└── .env.development / .env.production  # 环境变量（API 地址）
```

## 页面功能详解

### 仪表盘 `/`

```
统计卡片:
  ├── 总用户数
  ├── 总任务数
  ├── 进行中任务数
  └── 已标记数

ECharts 图表:
  ├── 任务状态分布饼图
  ├── 每日任务量趋势折线图（近 7 天）
  └── 模型使用频率柱状图
```

### 任务管理 `/tasks`

```mermaid
flowchart LR
    Tasks["任务列表<br/>分页 + 关键字搜索 + 类型/状态筛选"]
    Tasks -->|点击详情| Detail["/task/:id<br/>四图预览"]
    Tasks -->|点击下载| Download["下载单个结果<br/>PNG 或 ZIP"]
    Tasks -->|点击删除| Delete["删除任务<br/>含关联图片文件"]
```

- **四图预览**：OPT 灾前图 / SAR 灾后图 / 推理结果掩码 / Jet 热力图，并排展示
- **标记切换**：在预览界面可以直接标记/取消标记错误推理结果，填写备注

### 审查 `/review`

专门用于审查和标记明显错误的推理结果：
- 列出所有已完成的推理结果
- 管理员可逐条标记"结果错误"并添加备注
- 标记后的结果进入标记管理

### 标记管理 `/marks`

- 集中展示所有被标记的记录
- 缩略图预览（结果图缩略）
- 批量下载选中标记的结果 ZIP

### 模型管理 `/models`

AI 模型的完整 CRUD：
- **字段**：name, display_name, description, version, base_url（推理地址）, enabled
- **操作**：新增、编辑、启用/禁用、删除
- 每个模型可指向独立的推理服务地址（默认 `http://localhost:5000`）

### 管理员管理 `/admins`（仅 superadmin）

- 查看所有管理员列表
- 新建管理员（需 superadmin 权限）
- 删除管理员（需 superadmin 权限）

## 开发

```bash
cd rendererAdmin
npm install
npm run dev                 # Vite dev server，固定端口 5174
npm run build               # 生产构建 → dist/
npm run type-check          # vue-tsc 类型检查
```

## 依赖关系

| 方向 | 模块 | 方式 |
|------|------|------|
| **调用 →** | `backend` (Spring Boot :8080) | HTTP REST，Axios 直连 `/admin/...` |

管理端本身不被任何模块调用，纯消费后端管理 API。

## 注意事项

- **Hash 路由**：使用 `createWebHashHistory`，生产部署无需 Nginx `try_files` 回退配置
- **管理员认证**：JWT 中包含 `role=admin`，后端通过 `JwtAuthenticationFilter` 校验 `/admin/*` 路径
- **超级管理员**：role 值 1（super）/ 0（common），列表页和侧边栏动态显示
- **头像加载**：从 `http://host:8080/pictures/{hash}.webp` 加载（与用户前端共用静态资源路径）
- **侧边栏**：根据当前路由高亮菜单项，superadmin 额外显示"管理员管理"菜单
