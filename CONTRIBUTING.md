# Contributing to VibeProto

Thank you for your interest in contributing to **VibeProto**! Whether you are fixing a bug, improving documentation, hardening security, or adding a new feature, your help is welcome.

---

## Ways to Contribute

- **Report bugs** using the [Bug Report template](.github/ISSUE_TEMPLATE/bug_report.yml).
- **Suggest features** using the [Feature Request template](.github/ISSUE_TEMPLATE/feature_request.yml).
- **Submit Pull Requests** for bug fixes, tests, security hardening, documentation, or roadmap items.

---

## Development Setup

### Prerequisites

- **Node.js** 18+ (20+ recommended) and **npm**
- **Java** 17+ and **Maven** 3.9+
- **Docker** and **Docker Compose** v2+

### Running Locally

1. Fork and clone the repository:

   ```bash
   git clone https://github.com/<your-username>/vibeproto.git
   cd vibeproto
   ```

2. Start MySQL via Docker Compose:

   ```bash
   cd deploy
   docker compose up -d mysql
   ```

3. Start the backend (`http://localhost:8080`):

   ```bash
   cd backend
   mvn spring-boot:run -Dspring-boot.run.profiles=dev
   ```

4. Start the frontend (`http://localhost:5173`):

   ```bash
   cd frontend
   npm ci
   npm run dev
   ```

---

## Coding Conventions

### Backend (`backend/`)
- Package layout: `com.vibeproto.<module>.{controller,service,service.impl,entity,dto,vo,mapper,enums}`.
- Keep controllers thin (validation and HTTP mapping); place business logic in services.
- All REST APIs live under `/api/**` and return `Result<T>` (`{ code, message, data }`).
- Throw `BizException(code, message)` for expected business errors so `GlobalExceptionHandler` formats responses consistently.
- Database columns use `snake_case`; Java fields use `camelCase`.

### Frontend (`frontend/`)
- TypeScript `strict: true` is enforced via `vue-tsc --noEmit`.
- Place API modules in `src/api/`, Pinia stores in `src/stores/`, TypeScript types in `src/types/`, shared components in `src/components/common/`, and pages in `src/views/`.
- Keep `src/api/` aligned with `ApiResponse<T>` in `src/types/api.ts`.

---

## Verification Before Opening a PR

Please run the relevant checks locally before pushing:

```bash
# Frontend typecheck & production build
cd frontend
npm ci
npm run build

# Backend compile & package
cd backend
mvn -B package -DskipTests

# Validate Docker Compose syntax
docker compose --env-file deploy/.env.example -f deploy/docker-compose.yml config -q
```

---

## Pull Request Process

1. Create a feature or fix branch from `main` (e.g. `feat/minio-storage`, `fix/git-import-timeout`, `docs/improve-setup`).
2. Keep commits focused and descriptive (Conventional Commits like `feat:`, `fix:`, `docs:`, `chore:` are appreciated).
3. **Never commit secrets**, real server IPs, passwords, API keys, or local `.env` files.
4. Fill out the [Pull Request template](.github/PULL_REQUEST_TEMPLATE.md) clearly, including how you verified the changes.
5. Make sure all GitHub Actions CI checks pass.

---

## Security & Sensitive Data

If you discover a security vulnerability (for example in authentication, Docker build execution, or file handling), please **do not** disclose exploit details in a public issue. Reach out to the maintainer privately or use GitHub Security Advisories if enabled on the repository.
