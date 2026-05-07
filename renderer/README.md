# renderer — 用户前端

drawRoi 面向终端用户的 Web 前端应用，提供变化检测（单图 + 批量）、任务历史、API 控制台与用户系统。

## 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 框架 | Vue 3 (Composition API + `<script setup>`) | 3.5 |
| 语言 | TypeScript | 5.9 |
| 构建 | Vite | 7 |
| UI | Element Plus | 2.13 |
| 状态管理 | Pinia | 3 |
| 路由 | Vue Router (History 模式) | 5 |
| HTTP | Axios | 1.13 |
| 国际化 | vue-i18n | 9 |
| 图处理 | JSZip | 3.10 |
| 自动化 | unplugin-auto-import + unplugin-vue-components | — |

## 目录结构

```
renderer/
├── src/
│   ├── App.vue                    # 根组件：导航栏 + 路由出口 + 页脚
│   ├── main.ts                    # 入口：挂载 Pinia、i18n、Router
│   ├── router/index.ts            # 5 个路由，History 模式，不强制鉴权
│   ├── stores/auth.ts             # 用户登录态（JWT access + refresh token）
│   ├── api/
│   │   ├── service.ts             # 后端 API 调用（14 个函数）
│   │   └── model/editTaskModel.ts # TS 类型定义（EditTask, BatchEditTask …）
│   ├── utils/
│   │   ├── request.ts             # Axios 实例 + 拦截器（纯 HTTP，不弹 UI 消息）
│   │   ├── message.ts             # ElMessage 封装 + 3 秒去重
│   │   └── image.ts               # 图片 URL 前缀解析
│   ├── i18n/                      # 中/英文语言包
│   ├── views/
│   │   ├── home/                  # 首页（产品介绍）
│   │   ├── edit/                  # 单图检测页
│   │   ├── batch-edit/            # 批量检测页（含 ModelSetting、Record 组件）
│   │   ├── console/               # API 控制台（Key 管理 + 示例代码）
│   │   ├── task-history/          # 任务历史记录
│   │   └── navbar/                # 导航栏（含 SignInSignUp、UserInfo）
│   ├── components/                # 共享组件
│   │   ├── MainContainer.vue
│   │   ├── EditDetailDialog.vue
│   │   ├── BatchDetailDialog.vue
│   │   └── ...
│   └── assets/
├── index.html
├── vite.config.ts
├── package.json
└── tsconfig.json
```

## 对外接口（路由暴露）

| 路径 | 页面 | 鉴权 | 说明 |
|------|------|------|------|
| `/` | 首页 | 否 | 产品介绍 |
| `/edit` | 单图编辑 | 否（API 调用时校验） | 上传 OPT + SAR 图像，单图检测 |
| `/batch-edit` | 批量编辑 | 否（API 调用时校验） | 上传 ZIP 包批量检测 |
| `/console` | 控制台 | 否（API 调用时校验） | API Key 管理、curl/JS/Python 示例 |
| `/task-history` | 任务历史 | 否（API 调用时校验） | 查看历史任务、下载结果 |

用户端不强制登录路由守卫——未登录用户可浏览所有页面，仅在调用后端 API 时提示"请先登录"。

## 依赖关系

| 方向 | 模块 | 方式 |
|------|------|------|
| **调用 →** | `backend` (Spring Boot :8080) | HTTP REST API（Axios 直连 `http://localhost:8080`，无 Vite 代理） |
| **推送 ←** | `backend` | WebSocket（`ws://localhost:8080/ws/tasks/{taskId}`，任务进度实时推送） |

## 开发

```bash
cd renderer
npm install
npm run dev           # Vite dev server，默认端口 5173
npm run build         # 生产构建 → dist/
npm run type-check    # vue-tsc 类型检查
```

## 注意事项

- ElMessage CSS 在 `utils/message.ts` 中手动导入（`element-plus/theme-chalk/el-message.css`），unplugin 不会为模板外的函数调用自动注入样式
- 用户认证通过 JWT 双令牌机制：access token（30 分钟）+ refresh token（7 天），过期时自动派发 `drawroi:session-expired` 事件触发重新登录
