# VibeProto

English | [简体中文](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**A self-hosted prototype management, build, and release platform built for VibeCoding workflows.**

VibeProto helps product teams and developers organize AI-generated frontend prototypes (HTML, Vue, React, etc.) in one place—turning scattered ZIP archives, Git repos, and prompt notes into automated builds, immutable versioned previews, one-click rollbacks, and searchable project documentation.

---

## Why VibeProto?

When building prototypes rapidly with AI coding tools, teams quickly run into recurring friction:
- Prototype ZIPs and links are scattered across chats, local folders, and ad-hoc static hosts.
- Every iteration overwrites the previous demo, making side-by-side comparison or rollback painful.
- Requirement notes (PRDs) and the exact AI prompts that produced a prototype get lost over time.
- Sharing a clean, read-only preview list with stakeholders requires manual coordination.

VibeProto solves this with a structured project workspace covering source ingestion, containerized Node builds, static preview hosting, version history, PRDs, and prompt assets.

---

## Features

All features below are implemented in the current codebase:

- **Multi-Source Ingestion**
  - **ZIP Upload**: Upload `.zip` prototype archives (up to 1 GB) with upload progress tracking.
  - **Git Import**: Clone repositories (`git clone --depth 1`) with optional branch and commit hash checkout, automatically packaged into versioned source archives.
  - **Online HTML Creation**: Create single-file HTML prototypes directly in the browser.
  - **Source Download**: Download previously uploaded or imported source versions at any time.
- **Automated Builds & Live Logs**
  - Manage reusable and per-project **Build Profiles** (Node Docker image, install command, build command, output directory) with built-in HTML / Vue 3 / React templates.
  - Automatic detection of `package.json`: projects with `package.json` are built inside ephemeral Docker containers (`docker run --rm`); pure static/HTML archives are extracted directly.
  - Automatic sub-path rewriting (`<base href>` injection and `/assets/` path adjustment) so SPA bundles render reliably under `/projects/{code}/releases/{versionNo}/`.
  - Asynchronous build execution with polled build log viewer, cancel, and retry actions.
- **Versioned Releases & One-Click Rollback**
  - Every successful build produces an immutable release (`v1`, `v2`, ...) served via Nginx.
  - Maintains a `current` symlink per project and provides a one-click copyable latest preview URL.
  - Switch active versions or roll back to any historical release with one click.
- **Requirements & AI Prompt Knowledge Base**
  - **Project Documents**: Store Markdown-text PRDs (`prd`), page specs (`page_spec`), interaction specs (`interaction_spec`), and technical notes (`tech_note`), optionally linked to a specific release version.
  - **Prompt Assets**: Organize reusable prompts (`ui_style`, `page_gen`, `code_impl`, `iteration_task`) per project with one-click copy.
- **Role-Based Access & Administration**
  - JWT authentication with `SUPER_ADMIN`, `PRODUCT_MANAGER`, and `VIEWER` roles.
  - Dedicated read-only **Viewer Portal** (`/viewer/projects`) for stakeholders to browse and preview published versions.
  - Built-in User Management (create/edit/delete users, reset passwords) and System Settings management.

---

## Architecture & Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend** | Vue 3.5, TypeScript 5.8, Vite 6.2, Element Plus 2.9, Pinia 3.0, Vue Router 4.5, Axios |
| **Backend** | Java 17, Spring Boot 3.3, Spring Security + JJWT 0.12, MyBatis-Plus 3.5, Hutool, Lombok |
| **Data & Runtime** | MySQL 8.4 (metadata), Local Filesystem Storage (`STORAGE_ROOT` / `DEPLOY_ROOT`), Docker CLI (isolated Node builds), Nginx 1.27 (SPA proxy & static prototype server) |
| **Provisioned for Expansion** | Redis 7.4, MinIO, and Quartz are included in `deploy/docker-compose.yml` / `backend/pom.xml` for upcoming milestones |

### Repository Layout

```text
vibeproto/
├── backend/                    # Spring Boot 3 (Java 17 / Maven) REST API & build executor
│   ├── src/main/java/com/vibeproto/
│   │   ├── auth/               # JWT login, profile, role resolution
│   │   ├── build/              # Build profiles, build tasks, Docker/ZIP executor
│   │   ├── common/             # Security, CORS, exception handling, config properties
│   │   ├── document/           # Project requirement documents
│   │   ├── file/               # Local file storage service
│   │   ├── project/            # Project CRUD, archive, preview metadata
│   │   ├── prompt/             # AI prompt asset management
│   │   ├── release/            # Release versions, symlink switching & rollback
│   │   ├── source/             # ZIP upload, Git clone import, HTML creation, download
│   │   ├── system/             # Key-value system configuration
│   │   └── user/               # User & role management
│   ├── Dockerfile
│   └── pom.xml
├── frontend/                   # Vue 3 + Vite + TypeScript management console
│   ├── src/
│   │   ├── api/                # Axios API clients
│   │   ├── components/common/  # Dialogs, log drawer, preview card
│   │   ├── layouts/            # Main sidebar/header shell
│   │   ├── router/             # Role-aware routes & auth guard
│   │   ├── stores/             # Pinia stores
│   │   ├── types/              # TypeScript interfaces
│   │   └── views/              # Auth, Projects (+ 6 tabs), Build Tasks, System, Users, Viewer
│   ├── Dockerfile
│   ├── nginx.conf              # SPA hosting + /api & /projects reverse proxy
│   └── package.json
├── deploy/                     # Self-hosting deployment configs
│   ├── docker-compose.yml      # Full-stack Compose definition
│   ├── .env.example            # Environment variable template
│   ├── mysql/init/             # Schema DDL (01_schema.sql) & seed data (02_data.sql)
│   ├── nginx/nginx.conf        # Prototype static preview server config
│   └── server-init.sh          # Ubuntu server bootstrap script
├── docs/                       # Architecture, PRD, API, UI, and deployment guides (Chinese)
└── PLAN.md                     # Development plan & checklist
```

---

## Quick Start

### Option 1: Local Docker Compose

**Prerequisites:** Docker & Docker Compose v2+.

1. **Clone the repository**

   ```bash
   git clone https://github.com/lucienlichen/vibeproto.git
   cd vibeproto
   ```

2. **Create and configure `.env`**

   ```bash
   cp -n deploy/.env.example deploy/.env
   ```

   Edit `deploy/.env` and set strong values for at least:
   - `MYSQL_ROOT_PASSWORD` — MySQL administrator password
   - `DB_USER` and `DB_PASS` — separate application account created on first initialization of an empty database
   - `MINIO_ROOT_USER` and `MINIO_ROOT_PASSWORD` — administrator account. Provision separate `MINIO_ACCESS_KEY` and `MINIO_SECRET_KEY` before using object storage.
   - `JWT_SECRET` — Random secret string (**at least 32 characters**)
   - `BASE_PREVIEW_URL` — Base URL used to build preview links (keep `http://localhost:8081` for local Docker Compose, or set your HTTPS domain in production)

3. **Create host data directories** (or adjust `DEPLOY_ROOT` / `STORAGE_ROOT` in `deploy/.env`)

   ```bash
   sudo mkdir -p /opt/vibeproto/projects /opt/vibeproto/storage
   sudo chown -R "$USER:$USER" /opt/vibeproto
   ```

4. **Build and start all services**

   ```bash
   cd deploy
   docker compose up -d --build
   ```

5. **Open VibeProto**
   - Management Console: `http://localhost:8081`
   - Prototype Previews: `http://localhost:8081/projects/{code}/releases/{versionNo}/`
   - Default seeded admin account (from `deploy/mysql/init/02_data.sql`):
     - Username: `admin`
     - Password: `Admin@123`

   > **Security Notice:** Change the default `admin` password immediately after first login, and never expose an instance with default credentials to the public internet.

### Option 2: Local Development

**Prerequisites:** Node.js 18+ (20+ recommended), Java 17+, Maven 3.9+, Docker (for MySQL and Node build containers).

1. **Start MySQL**

   ```bash
   cd deploy
   docker compose up -d mysql
   ```

2. **Run the backend** (`http://localhost:8080`)

   ```bash
   cd backend
   mvn spring-boot:run -Dspring-boot.run.profiles=dev
   ```

   *(Note: Ensure MySQL password matches `backend/src/main/resources/application-dev.yml` or override via `DB_PASS` / `JWT_SECRET` environment variables.)*

3. **Run the frontend** (`http://localhost:5173`)

   ```bash
   cd frontend
   npm ci
   npm run dev
   ```

   Vite proxies `/api/*` requests to `http://localhost:8080`.

4. **Verify production builds locally**

   ```bash
   # Frontend typecheck & bundle
   cd frontend && npm run build

   # Backend compile & package
   cd backend && mvn package -DskipTests
   ```

---

## Core Workflow

```text
Create Project
     │
     ▼
Add Source Version (Upload ZIP / Git Clone / Create HTML)
     │
     ▼
Select or Customize Build Profile (Node image, install/build cmds, output dir)
     │
     ▼
Trigger Build Task ──▶ Inspect Build Logs ──▶ Auto-create Release (v1, v2, ...)
                                                     │
                                                     ▼
                                     Preview URL & One-Click Rollback
                                                     │
                                                     ▼
                                 Link PRDs & AI Prompts to the Project
```

---

## Live Demo & Deployment Notes

Because VibeProto is a **full-stack application** (Spring Boot API + MySQL + Docker-backed Node builds + Nginx preview serving), it cannot run as a pure static site on GitHub Pages.

For hosting a live demo or team instance:
1. Provision a Linux VM/VPS (2 vCPU / 4 GB RAM recommended) with Docker and Docker Compose.
2. Follow the [production guide](docs/更新与部署工作流.md). Keep `deploy/.env` and `deploy/docker-compose.override.yml` private on the server. Set `COMPOSE_FILE=docker-compose.yml:docker-compose.override.yml` in that environment file. Validate with `python3 deploy/release.py`. Approved releases use `python3 deploy/release.py --apply`.
3. Place an HTTPS reverse proxy (Nginx / Caddy / cloud load balancer) in front of port `8081` and set `BASE_PREVIEW_URL` to your HTTPS domain.
4. Create a `VIEWER` account if you want to share a read-only demo login with external visitors.

> **Security Advisory for Self-Hosting:** The backend container mounts `/var/run/docker.sock` to execute Node build containers (`BuildTaskExecutor`). Until container resource limits and command allowlisting are implemented, deploy VibeProto only within a trusted team or private network.

---

## Roadmap

Planned improvements grounded in [PLAN.md](PLAN.md) and the current codebase:

- [ ] **Security Hardening**: Enforce server-side `@PreAuthorize` role checks on admin APIs, add Docker build resource limits (`--cpus`, `--memory`) & command allowlists, remove default credential prefill in production builds, and add Redis-backed JWT revocation on logout.
- [ ] **Object Storage Integration**: Wire `FileStorageService` to MinIO (already provisioned in Compose) for source archives and build logs.
- [ ] **Automated Test Suite**: Add JUnit 5 backend tests and Vitest frontend tests in CI.
- [ ] **Git & Webhook Automation**: Support private Git credentials (HTTPS token / SSH key) and GitHub/GitLab/Gitea webhooks to trigger builds automatically.
- [ ] **Preview Enhancements**: QR code generation for mobile prototype previews and automated release screenshots.

---

## Documentation

- [Development Plan (`PLAN.md`)](PLAN.md)
- [System Architecture Design (ZH)](docs/VibeCoding%20原型管理系统.md)
- [Product Requirements Document / PRD (ZH)](docs/《VibeCoding%20原型管理系统》产品需求文档（PRD）.md)
- [Database & API Design (ZH)](docs/VibeCoding%20原型管理系统数据库与接口设计文档.md)
- [Frontend Pages & Interaction Spec (ZH)](docs/VibeCoding%20原型管理系统》前端页面与交互说明文档.md)
- [Update & Deployment Workflow (ZH)](docs/更新与部署工作流.md)

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request.

## License

This project is licensed under the [MIT License](LICENSE).
