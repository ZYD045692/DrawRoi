# 项目结构与开发范式总结 (Project Structure & Development Paradigm)

本项目是一个基于 **Vue 3** 生态系统的现代 Web 应用，遵循行业领先的工程化实践，兼顾开发效率、代码质量和系统可维护性。

---

## 1. 核心技术栈 (Technology Stack)

| 维度         | 技术选型                                                                                                                                   | 说明                                    |
| :----------- | :----------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------- |
| **基础框架** | [Vue 3](sslocal://flow/file_open?url=https%3A%2F%2Fvuejs.org%2F&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)                   | 使用 Composition API (`<script setup>`) |
| **构建工具** | [Vite 5+](sslocal://flow/file_open?url=https%3A%2F%2Fvitejs.dev%2F&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)                | 提供极速的热更新和优化后的生产构建      |
| **编程语言** | [TypeScript](sslocal://flow/file_open?url=https%3A%2F%2Fwww.typescriptlang.org%2F&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=) | 全量类型覆盖，确保代码健壮性            |
| **UI 框架**  | [Element Plus](sslocal://flow/file_open?url=https%3A%2F%2Felement-plus.org%2F&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)     | 响应式中后台组件库                      |
| **状态管理** | [Pinia](sslocal://flow/file_open?url=https%3A%2F%2Fpinia.vuejs.org%2F&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)             | 类型安全、轻量级的全局状态管理          |
| **路由管理** | [Vue Router](sslocal://flow/file_open?url=https%3A%2F%2Frouter.vuejs.org%2F&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)       | 标准化的单页应用路由方案                |
| **网络请求** | [Axios](sslocal://flow/file_open?url=https%3A%2F%2Faxios-http.com%2F&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)              | 封装统一的拦截器与 API 调用             |

---

## 2. 目录架构范式 (Directory Architecture)

项目采用了高度模块化的目录结构，实现了**关注点分离 (SoC)**：

```text
src/
├── api/                # 【服务层】API 请求定义
│   └── model/          # 后端接口的数据模型（TS Interface/Type）
├── assets/             # 静态资源（样式、图片等）
├── components/         # 【组件层】跨页面复用的公共 UI 组件
├── i18n/               # 【国际化】多语言配置
├── icons/              # 图标资源管理
├── router/             # 【路由层】页面导航配置
├── stores/             # 【状态层】Pinia 全局状态定义
├── utils/              # 【工具层】通用校验与辅助函数
├── views/              # 【页面层】按路由划分的视图组件
└── main.ts             # 应用入口文件
```

---

## 3. 数据通信与 Mock 机制 (Data & Mocking)

项目通过严格的类型定义与灵活的 Mock 机制，实现了前后端开发的解耦。

### 3.1 API 层级示意 (Architectural Schematic)

项目采用 **“请求、业务、模型”** 三层分离的模式：

1.  **网络实例层 (`src/utils/request.ts`)**：配置 Axios 全局拦截器（Base URL, Timeout, Token 注入）。
2.  **业务服务层 (`src/api/*.ts`)**：按业务领域划分接口组（如 `user.ts`, `record.ts`），负责具体的异步请求函数封装。
3.  **数据模型层 (`src/api/model/*.ts`)**：定义请求参数与响应数据的严格 TypeScript 接口。

### 3.2 API 类型定义 (Type Definitions)

- **统一建模 (`src/api/model/`)**：所有与后端交互的数据结构均在此定义。
  - **契约化**：通过定义 `UserInfo`, `EditModel` 等接口，确保了从网络层到 Store、再到 View 的全链路类型一致性。
  - **模块化隔离**：各模块的类型独立存放（如 `userInfoModel.ts`, `editModel.ts`），方便维护。

### 3.2 Mock 引用逻辑 (Mocking Strategy)

项目采用了**“组件级直接注入”**的 Mock 方案：

- **开发态注入**：在开发环境下，视图组件（如 `AuthStatus.vue`, `ModelSetting.vue`）会在 `onMounted` 生命周期内直接通过 `import` 引用 `src/mock/` 中的静态数据。
- **逻辑模拟**：Mock 数据通过传递给 Pinia Store（如 `authStore.signin(mockUser)`）来模拟真实登录或数据加载后的应用状态。
- **低成本迁移**：这种模式允许在后端接口就绪后，直接切换 API 调用而无需重构业务组件的大逻辑，保证了开发阶段的快速迭代。

---

## 4. 开发规范：视图与组件拆分标准 (Splitting Standards)

为了保证代码的可读性与复用性，本项目遵循以下严格的拆分规范。开发者在新增功能时应以此为准：

### 4.1 组件归属权准则 (Component Ownership)

根据**复用范围**与**业务耦合度**决定组件存放位置：

- **全局架构层 (`src/components/`)**：仅存放跨业务域、不含业务逻辑的底层通用元素。
- **业务逻辑层 (View-specific)**：凡是与特定业务流程强耦合、非全局普适的组件，**严禁**放入全局目录，必须收敛在所属业务视图文件夹内。

### 4.2 视图模块解构标准 (View Module Anatomy)

每个视图模块被视为一个独立的“自治功能岛”，遵循以下解构逻辑：

1.  **入口控制 (The Entry)**：强制使用统一的命名入口文件(index.vue)，负责全局布局拼装及最高层级的状态分发。
2.  **局部肢解 (Internal Decomposition)**：当界面复杂度或逻辑规模超过预设阈值时，必须将其分解为多个**局部功能部件**，并直接平铺在当前目录下。
3.  **逻辑外抽 (Logic Decoupling)**：视图特有的校验算法、数据转换逻辑或复杂常量，应抽离为同目录下的**支撑逻辑文件**，实现 UI 与逻辑的适度分离。

### 4.3 布局组件的上下文模式 (Context-Aware Pattern)

当顶层全局组件在不同执行环境（Context）下存在显著的交互行为或样式差异时，应采用**上下文变体**而非条件分支：

- **行为隔离**：根据环境差异拆分不同的实现版本，确保单一组件的圈复杂度（Cyclomatic Complexity）不随业务扩展而爆炸。
- **环境自适应**：每种变体仅关注其特定环境下的极致交互策略。

### 4.4 路由映射一致性 (Routing Consistency)

- **标准映射**：文件夹物理命名必须与逻辑 URI 路径段严格对应。
- **预测性获取**：利用统一的入口命名规范，通过构建工具实现高度可预测的按需加载（Code Splitting）。

---

## 5. 核心设计原则 (Design Principles)

### 5.1 自动化与极致体验 (Developer Experience)

- **零显式导入**: 通过 `unplugin-auto-import` 和 `unplugin-vue-components` 实现了组件与 API 的自动按需加载，大幅减少了样板代码。
- **按需图标**: 利用图标插件系统，Icon 资源像代码一样被管理和引用。

### 5.2 严格的类型约束 (Type-Driven Development)

- **契约驱动**: 所有 API 交互均在 `src/api/model` 中定义数据契约，确保前后端联调的准确性。
- **静态分析**: 通过 `vue-tsc` 在打包前强制进行全量类型检查，将错误控制在开发阶段。

### 5.3 现代化的工程保障 (Engineering Quality)

- **多维校检**: 结合 `ESLint`、`Prettier` 以及高性能的 `Oxlint`，全方位保证代码风格一致性与逻辑正确性。
- **自动化测试**: 预设 `Playwright` 环境，支持端到端 (E2E) 测试，保障核心业务链路稳定。
- **Mock 机制**: 独立的 `mock/` 模块允许前端在无后端环境下通过模拟接口先行开发。

---

## 6. 新增模块化规范

### 6.1 API 模块化组织策略

根据数据作用的视图或用途，在 `api` 文件夹下为每个视图/用途建立独立目录结构，示例：

```text
api/
├── model/          # 统一类型出口
│   ├── user.ts
│   └── dashboard.ts
├── user/           # 用户相关接口
└── dashboard/      # 仪表盘相关接口
```

- `api/model/xxx.ts` 中使用 `export interface` 统一定义类型
- 禁止在 `.vue` 组件内部定义业务类型接口

### 6.2 Mock 数据规范

- 所有模拟数据统一存放于 `src/mock/` 目录
- 禁止在组件、hooks、catch 块中硬编码 mock 数据
- 业务逻辑统一通过 import 引入 mock 数据

---

## 7. 总结 (Conclusion)

本项目是一个标准的**现代化、企业级 Vue 3 开发范本**。其结构严谨、工具链完善，适合进行大规模、长期维护的 Web 应用开发。
