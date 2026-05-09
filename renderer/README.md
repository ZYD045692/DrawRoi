# renderer — 用户前端

drawRoi 面向终端用户的 Web 前端应用，提供变化检测（单图 + 批量）、任务历史、API 控制台与用户系统。

---

## 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 框架 | Vue 3 (Composition API + `<script setup>`) | 3.5 |
| 语言 | TypeScript | 5.9 |
| 构建 | Vite | 7 |
| UI 库 | Element Plus | 2.13 |
| 状态管理 | Pinia | 3 |
| 路由 | Vue Router (History 模式) | 5 |
| HTTP | Axios | 1.13 |
| 国际化 | vue-i18n | 9 |
| 图处理 | JSZip | 3.10 |
| 自动化导入 | unplugin-auto-import + unplugin-vue-components | — |

## 路由与页面

```mermaid
flowchart TB
    Home["/ (首页)<br/>产品介绍、快速入口"] -->|导航| Edit
    Home -->|导航| BatchEdit
    Home -->|导航| Console
    Home -->|导航| TaskHistory

    Edit["/edit (单图检测)<br/>上传 OPT+SAR → 选模型 → 推理 → 预览+下载"]
    BatchEdit["/batch-edit (批量检测)<br/>上传 ZIP → 选模型 → 推理 → 预览+下载"]
    Console["/console (API 控制台)<br/>API Key 管理 + 代码示例"]
    TaskHistory["/task-history (任务历史)<br/>分页查看 + 状态轮询 + 下载"]

    subgraph auth [用户认证]
        Login["登录/注册弹窗"]
        JWT["JWT access + refresh token<br/>30min / 7天"]
    end

    Edit -->|未登录时调用API| Login
    BatchEdit -->|未登录时调用API| Login
    Login --> JWT
```

**鉴权策略**：不强制登录路由守卫。未登录用户可浏览所有页面，仅在调用后端 API 时弹出登录提示。

## 目录结构

```
renderer/
├── src/
│   ├── App.vue                        # 根组件：导航栏 + 路由出口 + 页脚
│   ├── main.ts                        # 入口：挂载 Pinia、i18n、Router
│   ├── router/index.ts                # 5 个路由，History 模式
│   ├── stores/auth.ts                 # 用户认证状态（JWT access + refresh token 管理）
│   ├── api/
│   │   ├── service/                   # 后端 API 调用封装（按模块拆分）
│   │   │   ├── index.ts               # 统一导出
│   │   │   ├── authService.ts         # 注册/登录/登出/刷新
│   │   │   ├── taskService.ts         # 任务 CRUD
│   │   │   ├── modelService.ts        # 模型列表查询
│   │   │   └── apiKeyService.ts       # API Key 管理
│   │   └── model/                     # TypeScript 类型定义
│   │       └── editTaskModel.ts       # EditTask, BatchEditTask 等
│   ├── utils/
│   │   ├── request.ts                 # Axios 实例 + 拦截器（纯 HTTP，不弹 UI 消息）
│   │   ├── message.ts                 # ElMessage 封装 + 3 秒去重
│   │   ├── console.ts                 # 统一控制台日志（[DrawROI] 前缀 + 时间戳 + 颜色）
│   │   ├── image.ts                   # 图片 URL 前缀解析
│   │   └── taskWebSocket.ts           # WebSocket 连接管理（任务进度推送）
│   ├── i18n/
│   │   ├── zh-CN.ts                   # 中文语言包
│   │   └── en.ts                      # 英文语言包
│   ├── views/
│   │   ├── home/index.vue             # 首页（项目介绍、功能入口卡片）
│   │   ├── edit/
│   │   │   ├── index.vue              # 单图检测页（主页面）
│   │   │   ├── ModelSetting.vue       # 模型选择 + 图片上传 + 检测触发
│   │   │   └── TaskHistory.vue        # 当前检测任务历史
│   │   ├── batch-edit/
│   │   │   ├── index.vue              # 批量检测页
│   │   │   ├── BatchEditModelSetting.vue  # 批量模型设置
│   │   │   └── Record.vue             # 批量结果记录
│   │   ├── console/index.vue          # API 控制台（Key 管理 + curl/JS/Python 示例）
│   │   ├── task-history/index.vue     # 任务历史记录页
│   │   └── navbar/                    # 导航栏组件
│   │       ├── index.vue              # 内页导航栏
│   │       ├── AuthStatus.vue         # 登录状态指示
│   │       ├── SignInSignUp.vue       # 登录/注册弹窗
│   │       ├── UserAvatar.vue         # 用户头像
│   │       ├── UserInfo.vue           # 用户信息面板
│   │       └── LanguageDropdown.vue   # 语言切换
│   ├── components/                    # 共享组件
│   │   ├── MainContainer.vue          # 页面布局容器
│   │   ├── EditDetailDialog.vue       # 单图结果预览弹窗
│   │   ├── BatchDetailDialog.vue      # 批量结果预览弹窗
│   │   ├── AuthButton.vue             # 认证按钮
│   │   ├── AuthInput.vue              # 认证输入框
│   │   ├── CloseButton.vue            # 关闭按钮
│   │   ├── HomeNavbarButton.vue       # 首页导航按钮
│   │   ├── NavbarButton.vue           # 内页导航按钮
│   │   ├── Starfield.vue              # 首页星空背景动画
│   │   ├── TaskCard.vue               # 任务卡片
│   │   └── AppLogo.vue                # 应用 Logo
│   ├── mock/                          # Mock 数据（开发调试）
│   ├── assets/                        # 静态资源
│   └── icons/                         # SVG 图标
├── index.html
├── vite.config.ts
├── package.json
├── tsconfig.json
└── .env.development / .env.production  # 环境变量（API 地址）
```

## 关键业务流程

### 单图检测

```
用户上传 OPT + SAR 图片 → 选择模型 → 点击检测
    → TaskService 发送 POST /tasks/single
    → 后端创建任务，返回 taskId
    → 建立 WebSocket 连接 ws://host/ws/tasks/{taskId}
    → 实时接收推理进度（5%, 30%, 80%, 100%）
    → 结果预览（二值掩码 + Jet 热力图）
    → 可下载 PNG 结果
```

### 批量检测

```
用户上传 ZIP 包（含 A/ 和 B/ 目录）→ 选择模型 → 批量检测
    → TaskService 发送 POST /tasks/batch
    → 后端逐批转发 Flask 推理
    → WebSocket 实时推送进度
    → 表格展示每张图片的掩码 + 热力图缩略图
    → 可下载 ZIP 结果包
```

### 用户认证

```
登录/注册 → 后端返回 JWT (access + refresh token)
    → 存入 Pinia (auth store) + localStorage
    → Axios 拦截器自动附加 Bearer token
    → access token 过期 → 自动用 refresh token 刷新
    → refresh token 过期 → 派发 drawroi:session-expired 事件 → 跳转登录
```

## 开发

```bash
cd renderer
npm install
npm run dev                 # Vite dev server，默认端口 5173
npm run build               # 生产构建 → dist/
npm run type-check          # vue-tsc 类型检查
npm run lint                # oxlint + eslint --fix
npm run format              # prettier
```

## 依赖关系

| 方向 | 模块 | 方式 |
|------|------|------|
| **调用 →** | `backend` (Spring Boot :8080) | HTTP REST (Axios 直连，VITE_API_BASE_URL) |
| **推送 ←** | `backend` | WebSocket (`ws://host:8080/ws/tasks/{taskId}`) |

## 注意事项

- **ElMessage CSS**：在 `utils/message.ts` 中手动导入 `element-plus/theme-chalk/el-message.css`，因为 unplugin 不会为模板外的函数调用自动注入样式
- **JWT 双令牌**：access token 30 分钟 + refresh token 7 天，过期时自动派发 `drawroi:session-expired` 事件触发重新登录
- **路由模式**：History 模式（`createWebHistory`），生产环境需 Nginx 配置 `try_files $uri $uri/ /index.html`
- **请求层**：`api/service/` 目录按模块拆分（auth/task/model/apiKey），统一通过 `index.ts` 导出
- **WebSocket**：`utils/taskWebSocket.ts` 封装了连接创建、心跳、重连、消息分发逻辑
- **国际化**：完整中英文语言包，通过 `vue-i18n` 的 `t()` 函数使用，语言选项在导航栏右下角
