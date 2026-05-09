# 部署

## 环境要求

| 软件 | 版本 |
|------|------|
| Docker | 29+ |
| Docker Compose | V2 |
| Git | — |

## 服务器目录

```
/                       ← Linux 根
└── DrawRoi/            ← git 仓库（根目录下），所有命令在此执行
    ├── backend/          ← Spring Boot 后端源码
    ├── renderer/         ← 用户前端源码
    ├── rendererAdmin/    ← 管理前端源码
    ├── model/            ← 推理服务（Flask）
    ├── dist/             ← 构建产物（提交到 git）
    └── docker-compose.yml
```

## 首次部署

```bash
cd /
git clone <仓库地址> DrawRoi
cd /DrawRoi
docker compose up -d
```

启动顺序由 `depends_on` 控制：MySQL（健康检查通过）→ model → backend → nginx。
首次启动会自动执行 `backend/db/drawroi.sql` 建表。

## 更新部署

代码变更后重新构建并启动有变动的服务：

```bash
cd /DrawRoi
git pull
docker compose up -d --build
```

`--build` 会重新构建镜像，不加则只重启容器。仅 backend 代码变了也可以只重启单个服务：

```bash
docker compose restart backend
```

## 构建说明

`docker-compose.yml` 中每个服务的 `build` 定义了构建方式：

| 服务 | 构建上下文 | 说明 |
|------|----------|------|
| `model` | 当前目录（`/DrawRoi/`） | 基于 `pyproject1.toml` 装依赖（flask/pillow，无 torch），拷 `api1.py` |
| `backend` | `./backend/` | 多阶段构建：Maven 编译打包 → JRE 运行，`pom.xml` 和 `src/` 基于 backend/ 目录 |

## 服务说明

| 服务 | 端口 | 说明 |
|------|------|------|
| `mysql` | 3306 | 数据库，数据持久化在 `mysql_data` 卷 |
| `model` | 5000 | 推理服务 |
| `backend` | 8080 | Spring Boot API |
| `nginx` | 80/443 | 反向代理 + 静态文件 |

## 常用命令

```bash
# 查看日志
docker compose logs -f          # 全部服务
docker compose logs -f backend  # 指定服务

# 重启单个服务
docker compose restart backend

# 停止/启动
docker compose stop
docker compose start
docker compose down

# 进入容器
docker compose exec backend sh
docker compose exec mysql mysql -uroot -p123456 drawroi
```
