# VibeProto（VibeCoding 原型管理系统）

[English](README.md) | 简体中文

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**面向 VibeCoding 工作流的自托管前端原型管理、自动构建与版本发布平台。**

VibeProto 帮助产品团队与开发者集中管理 AI 编程工具生成的前端原型（HTML / Vue / React 等），将分散的压缩包、Git 仓库和提示词笔记转化为自动构建、不可变版本预览、一键回滚与可检索的项目知识库。

---

## 解决什么问题？

在使用 AI 工具高频生成与迭代前端原型时，团队通常会遇到以下痛点：
- 原型 ZIP 包和预览链接散落在聊天记录、本地目录与临时静态空间中，难以查找。
- 每次更新覆盖旧版本，无法对比历史版本或快速回滚。
- 需求文档（PRD）与生成原型的 AI 提示词资产难以与版本关联沉淀。
- 向业务方或外部干系人分享只读预览列表需要反复手动整理。

VibeProto 在单一工作台中打通「源码纳管 → 容器化构建 → 静态预览发布 → 历史回滚 → 文档与提示词沉淀」完整闭环。

---

## 核心功能

以下功能均已在当前代码库中实际实现：

- **多方式源码纳管**
  - **ZIP 上传**：支持上传最大 1 GB 的 `.zip` 源码包，带实时上传进度条。
  - **Git 仓库导入**：支持服务端浅克隆（`git clone --depth 1`）并指定分支或 Commit Hash，自动打包归档为源码版本。
  - **在线创建 HTML**：直接在浏览器中编写或粘贴单文件 HTML 原型。
  - **源码下载**：支持随时下载已上传或导入的历史源码版本。
- **自动构建与日志追踪**
  - 支持项目级与默认模板化的 **构建配置（Build Profile）**（内置 HTML / Vue 3 / React 默认模板，可自定义 Node 镜像、安装命令、构建命令与产物目录）。
  - 自动识别 `package.json`：包含 `package.json` 的项目自动启动临时 Docker 容器（`docker run --rm`）执行安装与构建；纯静态/HTML 压缩包则直接解压发布。
  - 自动子路径适配：构建完成后自动向 `index.html` 注入 `<base href="/projects/{code}/releases/{versionNo}/">` 并修正 `/assets/` 路径，保证 SPA 产物在子路径下正常加载。
  - 异步构建执行，支持全局/项目维度任务列表、轮询查看实时构建日志、取消构建与失败重试。
- **版本发布与一键回滚**
  - 构建成功后自动生成不可变发布版本（`v1`、`v2`...）并由 Nginx 提供静态预览服务。
  - 自动维护项目 `current` 软链接，支持一键复制 `latest` 预览地址。
  - 支持将任意历史版本设为当前版本或一键回滚，并保护当前生效版本不被误删。
- **需求文档与 AI 提示词资产**
  - **需求文档**：以 Markdown 文本管理 PRD（`prd`）、页面说明（`page_spec`）、交互说明（`interaction_spec`）与技术说明（`tech_note`），支持关联发布版本。
  - **提示词资产**：按类型（`ui_style`、`page_gen`、`code_impl`、`iteration_task`）沉淀项目 AI 提示词，支持一键复制。
- **角色权限与系统管理**
  - 基于 JWT 的登录认证，内置 `SUPER_ADMIN`（超级管理员）、`PRODUCT_MANAGER`（产品经理）与 `VIEWER`（访客）角色。
  - 为 `VIEWER` 角色提供独立的只读 **访客预览视图**（`/viewer/projects`），方便干系人查看可预览版本。
  - 内置用户管理（增删改、重置密码）与系统参数配置界面。

---

## 技术栈与目录结构

| 层级 | 技术选型 |
|------|---------|
| **前端** | Vue 3.5、TypeScript 5.8、Vite 6.2、Element Plus 2.9、Pinia 3.0、Vue Router 4.5、Axios |
| **后端** | Java 17、Spring Boot 3.3、Spring Security + JJWT 0.12、MyBatis-Plus 3.5、Hutool、Lombok |
| **数据与运行环境** | MySQL 8.4（业务元数据）、本地文件系统存储（`STORAGE_ROOT` / `DEPLOY_ROOT`）、Docker CLI（隔离执行 Node 构建）、Nginx 1.27（前端反代与原型静态预览） |
| **预留扩展组件** | `deploy/docker-compose.yml` 与 `backend/pom.xml` 已预置 Redis 7.4、MinIO 与 Quartz，供后续版本接入 |

```text
vibeproto/
├── backend/                    # Spring Boot 3（Java 17 / Maven）后端 API 与构建执行器
│   ├── src/main/java/com/vibeproto/
│   │   ├── auth/               # JWT 登录、当前用户、角色解析
│   │   ├── build/              # 构建配置、构建任务、Docker/ZIP 构建执行器
│   │   ├── common/             # 安全配置、跨域、全局异常、配置属性
│   │   ├── document/           # 项目需求文档
│   │   ├── file/               # 本地文件存储服务
│   │   ├── project/            # 项目 CRUD、归档、预览信息
│   │   ├── prompt/             # AI 提示词资产
│   │   ├── release/            # 发布版本、软链接切换与回滚
│   │   ├── source/             # ZIP 上传、Git 克隆导入、在线 HTML、下载
│   │   ├── system/             # 系统键值对配置
│   │   └── user/               # 用户与角色管理
│   ├── Dockerfile
│   └── pom.xml
├── frontend/                   # Vue 3 + Vite + TypeScript 管理控制台
│   ├── src/
│   │   ├── api/                # Axios 接口封装
│   │   ├── components/common/  # 通用弹窗、日志抽屉、预览卡片
│   │   ├── layouts/            # 侧边栏与顶栏布局
│   │   ├── router/             # 路由与角色守卫
│   │   ├── stores/             # Pinia 状态管理
│   │   ├── types/              # TypeScript 类型定义
│   │   └── views/              # 登录、项目详情（6个Tab）、构建任务、系统设置、用户、访客视图
│   ├── Dockerfile
│   ├── nginx.conf              # 前端 SPA 托管 + /api 与 /projects 反代
│   └── package.json
├── deploy/                     # 自托管部署配置
│   ├── docker-compose.yml      # 全栈编排文件
│   ├── .env.example            # 环境变量模板
│   ├── mysql/init/             # 数据库建表（01_schema.sql）与初始数据（02_data.sql）
│   ├── nginx/nginx.conf        # 原型预览静态文件服务配置
│   └── server-init.sh          # Ubuntu 服务器初始化脚本
├── docs/                       # 架构设计、PRD、数据库/接口、页面交互与部署文档
└── PLAN.md                     # 开发计划与进度清单
```

---

## 快速开始

### 方式一：本地 Docker Compose

**前置条件：** 已安装 Docker 及 Docker Compose v2+。

1. **克隆仓库**

   ```bash
   git clone https://github.com/lucienlichen/vibeproto.git
   cd vibeproto
   ```

2. **准备环境变量**

   ```bash
   cp -n deploy/.env.example deploy/.env
   ```

   编辑 `deploy/.env`，至少修改以下配置：
   - `MYSQL_ROOT_PASSWORD`：数据库管理员密码
   - `DB_USER`、`DB_PASS`：独立业务账号，仅首次初始化空数据库时自动创建
   - `MINIO_ROOT_USER`、`MINIO_ROOT_PASSWORD`：对象存储管理账号。启用存储前需单独创建业务用的 `MINIO_ACCESS_KEY`、`MINIO_SECRET_KEY`。
   - `JWT_SECRET`：随机 JWT 签名密钥（**至少 32 位字符**）
   - `BASE_PREVIEW_URL`：原型预览基础地址（本地运行保持 `http://localhost:8081`，线上反代部署请改为您的 HTTPS 域名）

3. **创建宿主机数据目录**（或修改 `deploy/.env` 中的 `DEPLOY_ROOT` / `STORAGE_ROOT`）

   ```bash
   sudo mkdir -p /opt/vibeproto/projects /opt/vibeproto/storage
   sudo chown -R "$USER:$USER" /opt/vibeproto
   ```

4. **构建并启动服务**

   ```bash
   cd deploy
   docker compose up -d --build
   ```

5. **访问系统**
   - 管理控制台：`http://localhost:8081`
   - 原型预览路径：`http://localhost:8081/projects/{code}/releases/{versionNo}/`
   - 初始管理员账号（定义在 `deploy/mysql/init/02_data.sql`）：
     - 用户名：`admin`
     - 密码：`Admin@123`

   > **安全提示：** 首次登录后请立即修改默认 `admin` 密码，切勿将使用默认凭据的实例暴露在公网。

### 方式二：本地开发启动

**前置条件：** Node.js 18+（推荐 20+）、Java 17+、Maven 3.9+、Docker（用于运行 MySQL 及 Node 构建容器）。

1. **启动 MySQL**

   ```bash
   cd deploy
   docker compose up -d mysql
   ```

2. **启动后端**（监听 `http://localhost:8080`）

   ```bash
   cd backend
   mvn spring-boot:run -Dspring-boot.run.profiles=dev
   ```

   *（请确认数据库密码与 `backend/src/main/resources/application-dev.yml` 一致，或通过 `DB_PASS` / `JWT_SECRET` 环境变量覆盖。）*

3. **启动前端**（监听 `http://localhost:5173`）

   ```bash
   cd frontend
   npm ci
   npm run dev
   ```

   Vite 开发服务器已配置将 `/api/*` 自动代理到 `http://localhost:8080`。

4. **本地验证构建**

   ```bash
   # 前端类型检查与生产构建
   cd frontend && npm run build

   # 后端编译打包
   cd backend && mvn package -DskipTests
   ```

---

## 核心业务流程

```text
创建原型项目
     │
     ▼
提交源码版本（上传 ZIP / Git 克隆导入 / 在线创建 HTML）
     │
     ▼
选择或自定义构建配置（Node 镜像、安装/构建命令、产物目录）
     │
     ▼
发起构建任务 ──▶ 实时查看构建日志 ──▶ 自动生成发布版本（v1, v2...）
                                                │
                                                ▼
                                    复制 latest 预览地址 / 一键回滚
                                                │
                                                ▼
                                    关联维护需求文档与 AI 提示词资产
```

---

## 在线演示与自托管建议

由于 VibeProto 是包含 **Spring Boot 后端、MySQL 数据库、Docker 容器化构建和 Nginx 静态发布** 的全栈应用，无法通过 GitHub Pages 等纯静态托管平台运行完整功能。

如需搭建团队服务或对外演示环境，推荐方案如下：
1. 准备一台支持 Docker / Docker Compose 的 Linux 云服务器（建议 2 核 4 GB 以上）。
2. 按[生产发布说明](docs/更新与部署工作流.md)保留服务器本地的 `deploy/.env` 和 `deploy/docker-compose.override.yml`。执行 `python3 deploy/release.py` 预检，获准发布时执行 `python3 deploy/release.py --apply`。
3. 在宿主机前配置 HTTPS 反向代理（Nginx / Caddy / 云负载均衡）回源至 `8081` 端口，并将 `BASE_PREVIEW_URL` 设为您的 HTTPS 域名。
4. 如需对外提供只读演示，可创建 `VIEWER` 角色账号供访客浏览已发布原型。

> **自托管安全说明：** 后端容器默认挂载宿主机 `/var/run/docker.sock` 以执行 Node 构建容器（`BuildTaskExecutor`）。在完成容器资源限制（CPU/内存）与构建命令白名单加固前，建议仅在受信任的团队内部网络中使用。

---

## 路线图

基于 [PLAN.md](PLAN.md) 与当前实现状态，后续规划包括：

- [ ] **安全加固**：在后端管理接口补充服务端角色权限校验（`@PreAuthorize`）、为 Docker 构建容器添加 `--cpus`/`--memory` 资源限制与命令白名单、生产环境移除登录页默认密码预填、接入 Redis 实现 JWT 登出黑名单。
- [ ] **对象存储接入**：将 `FileStorageService` 对接 MinIO（已在 Docker Compose 中预置），统一托管源码包与构建日志。
- [ ] **自动化测试**：补充 JUnit 5 后端单元测试与 Vitest 前端单元测试并接入 CI。
- [ ] **Git 认证与 Webhook**：支持私有仓库 HTTPS Token / SSH Key 配置，以及 GitHub/GitLab/Gitea Webhook 自动触发构建。
- [ ] **预览体验增强**：原型预览二维码生成与发布版本自动截图。

---

## 设计文档索引

- [开发计划（PLAN.md）](PLAN.md)
- [系统架构设计](docs/VibeCoding%20原型管理系统.md)
- [产品需求文档（PRD）](docs/《VibeCoding%20原型管理系统》产品需求文档（PRD）.md)
- [数据库与接口设计文档](docs/VibeCoding%20原型管理系统数据库与接口设计文档.md)
- [前端页面与交互说明文档](docs/VibeCoding%20原型管理系统》前端页面与交互说明文档.md)
- [更新与部署工作流](docs/更新与部署工作流.md)

---

## 参与贡献

欢迎提交 Issue 与 Pull Request！开始前请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
