# 部署

## 环境要求

| 软件 | 版本 |
|------|------|
| Docker | 29+ |
| Docker Compose | V2 |
| Git | — |

## 生产环境

| 应用 | 访问地址 |
|------|---------|
| 用户端 | [https://drawroi.top](https://drawroi.top) |
| 管理端 | [https://drawroi.top/admin/](https://drawroi.top/admin/) |

## 服务器目录

```
~/
└── DrawRoi/            ← git 仓库（家目录下），所有命令在此执行
    ├── backend/          ← Spring Boot 后端源码
    ├── renderer/         ← 用户前端源码
    ├── rendererAdmin/    ← 管理前端源码
    ├── model/            ← 推理服务（Flask）
    ├── conf/nginx/       ← Nginx 生产配置
    ├── dist/             ← 构建产物（提交到 git）
    └── docker-compose.yml
```

## Docker 挂载目录

| 宿主机路径 | 挂载至 | 说明 |
|-----------|--------|------|
| `/var/drawroidata/` | backend 容器 `/var/drawroidata/` | 上传影像、推理结果 |
| `/var/ssl/` | nginx 容器 `/var/ssl/` | SSL 证书 |
| `/var/log/nginx/` | nginx 容器 `/var/log/nginx/` | Nginx 日志 |
| `/var/cache/nginx/` | nginx 容器 `/var/cache/nginx/` | Nginx 缓存 |

## 首次部署

```bash
cd /
git clone <仓库地址> DrawRoi
cd ~/DrawRoi
docker compose up -d
```

启动顺序由 `depends_on` 控制：MySQL（健康检查通过）→ model → backend → nginx。
首次启动会自动执行 `backend/db/drawroi.sql` 建表。

## 更新部署

代码变更后重新构建并启动有变动的服务：

```bash
cd ~/DrawRoi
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
| `model` | `./model/` | 基于 `pyproject1.toml` 装依赖（flask/pillow，无 torch），拷 `api1.py` |
| `backend` | `./backend/` | 多阶段构建：Maven 编译打包 → JRE 运行，`pom.xml` 和 `src/` 基于 backend/ 目录 |

## 服务说明

| 服务 | 端口 | 说明 |
|------|------|------|
| `mysql` | 3306 | 数据库，数据持久化在 `mysql_data` 卷 |
| `model` | 5000 | 推理服务，Docker 内部地址 `http://drawroi-python-1:5000` |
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
docker compose down -v              # 同时删除数据卷（MySQL 重置）

# 进入容器
docker compose exec backend sh
docker compose exec mysql mysql -uroot -p123456 drawroi
```

## 故障排查

### `Public Key Retrieval is not allowed`

MySQL 8.0 默认使用 `caching_sha2_password` 认证插件，连接时 JDBC 驱动需要检索服务器公钥。

`docker-compose.yml` 已配置 `command: --default-authentication-plugin=mysql_native_password`，但**该参数仅在 MySQL 首次初始化时生效**（即 `mysql_data` 卷为空时）。如果卷中已有旧数据，root 用户早已以 `caching_sha2_password` 创建，改 command 不会追溯修改。

**解决方法**：强制重建镜像（确保最新配置打入 JAR）+ 销毁旧数据卷 + 重启。

```bash
# 1. 强制重建镜像（跳过 Docker/Maven 缓存）
docker compose build --no-cache backend

# 2. 销毁旧 MySQL 数据卷，让 MySQL 以 mysql_native_password 初始化
docker compose down -v

# 3. 重新启动
docker compose up -d
```

⚠ `-v` 会清空数据库，仅适用于开发/测试环境或确认数据可丢弃时。生产环境应导出数据后恢复，或改用 JDBC URL 参数 `allowPublicKeyRetrieval=true`。

### Docker 镜像拉取失败

国内网络环境下 Docker Hub 镜像可能拉取超时或被墙。使用 DaoCloud 镜像前缀替代：

```bash
docker pull m.daocloud.io/docker.io/library/python:3.12-slim
docker pull m.daocloud.io/docker.io/library/maven:3.9-amazoncorretto-21
docker pull m.daocloud.io/docker.io/library/eclipse-temurin:21-jre-noble
```

格式为 `m.daocloud.io/docker.io/library/<镜像名>:<tag>`。拉取成功后正常执行 `docker compose up -d --build` 即可。
