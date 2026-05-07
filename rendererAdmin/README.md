# rendererAdmin — 管理员前端

drawRoi 面向系统管理员的后台管理 Web 应用，提供仪表盘、用户管理、任务审查、标记管理、模型配置与管理员管理。

## 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 框架 | Vue 3 (Composition API + `<script setup>`) | 3.5 |
| 语言 | TypeScript | 5.9 |
| 构建 | Vite | 7 |
| UI | Element Plus | 2.13 |
| 图表 | ECharts + vue-echarts | 6 + 8 |
| 状态管理 | Pinia | 3 |
| 路由 | Vue Router (Hash 模式 + 登录守卫) | 5 |
| HTTP | Axios | 1.13 |
| 图处理 | JSZip | 3.10 |
| 自动化 | unplugin-auto-import + unplugin-vue-components | — |

## 目录结构

```
rendererAdmin/
├── src/
│   ├── App.vue                     # 根组件：侧边栏 + 路由出口
│   ├── main.ts                     # 入口：挂载 Pinia、Router
│   ├── router/index.ts             # 9 条路由，Hash 模式，未登录重定向 /login
│   ├── stores/adminAuth.ts         # 管理员登录态（JWT，独立于用户认证）
│   ├── api/
│   │   ├── service.ts              # 后端管理 API 调用
│   │   └── model/adminModel.ts     # TS 类型定义
│   ├── utils/
│   │   ├── request.ts              # Axios 实例 + 拦截器
│   │   ├── message.ts              # ElMessage 封装 + 3 秒去重
│   │   ├── image.ts                # 图片 URL 前缀解析
│   │   └── pages.ts                # 页面标题配置
│   ├── views/
│   │   ├── login/index.vue         # 管理员登录
│   │   ├── dashboard/index.vue     # 仪表盘（统计卡片 + ECharts 图表）
│   │   ├── users/index.vue         # 用户管理
│   │   ├── tasks/index.vue         # 任务管理（搜索、过滤）
│   │   ├── task-detail/index.vue   # 任务详情（四图预览 + 标记切换）
│   │   ├── review/index.vue        # 任务审查
│   │   ├── marks/index.vue         # 标记管理（筛选、批量下载）
│   │   ├── models/index.vue        # 模型管理（CRUD）
│   │   └── admins/index.vue        # 管理员管理（仅 superadmin 可见操作）
│   └── components/
│       ├── Sidebar.vue             # 侧边栏导航
│       └── ...
├── index.html
├── vite.config.ts
├── package.json
└── tsconfig.json
```

## 对外接口（路由暴露）与鉴权

| 路径 | 页面 | 鉴权 | superadmin 才可见 |
|------|------|------|-------------------|
| `/login` | 管理员登录 | 否 | — |
| `/` | 仪表盘 | 需登录 | — |
| `/users` | 用户管理 | 需登录 | — |
| `/tasks` | 任务管理 | 需登录 | — |
| `/task/:id` | 任务详情 | 需登录 | — |
| `/review` | 任务审查 | 需登录 | — |
| `/marks` | 标记管理 | 需登录 | — |
| `/models` | 模型管理 | 需登录 | — |
| `/admins` | 管理员管理 | 需登录 | 新建/删除 |

路由守卫：未登录自动跳转 `/login`；已登录访问 `/login` 自动跳转 `/`。

## 依赖关系

| 方向 | 模块 | 方式 |
|------|------|------|
| **调用 →** | `backend` (Spring Boot :8080) | HTTP REST API，Axios 直连 `http://localhost:8080/admin/...` |

管理端本身不被任何模块调用，纯消费后端管理 API。

## 开发

```bash
cd rendererAdmin
npm install
npm run dev           # Vite dev server，固定端口 5174
npm run build         # 生产构建 → dist/
npm run type-check    # vue-tsc 类型检查
```

## 注意事项

- 管理端使用 **Hash 路由**（`createWebHashHistory`），生产部署无需 Nginx 回退
- 管理员认证独立于普通用户：JWT 中包含 `role=admin`，后端通过 `JwtAuthenticationFilter` 校验 `/admin/**` 路径
- 头像从 `http://localhost:8080/pictures/{hash}.webp` 加载
- 角色列展示英文 `super`/`common`（role 值 1/0）
