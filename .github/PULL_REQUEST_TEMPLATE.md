## Summary

<!-- Briefly describe what this PR changes and why. -->

## Type of Change

- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Security / hardening
- [ ] Chore / CI / build / refactor

## Related Issue

<!-- Link any related issue, e.g., Closes #123 -->

## Verification

<!-- List the commands you ran and their results. -->

- [ ] `cd frontend && npm ci && npm run build`
- [ ] `cd backend && mvn -B package -DskipTests`
- [ ] `docker compose --env-file deploy/.env.example -f deploy/docker-compose.yml config -q`
- [ ] Tested manually (describe steps if applicable)

## Security & Hygiene Checklist

- [ ] No secrets, tokens, passwords, private IPs, or personal domains were committed
- [ ] Docs and `.env.example` updated if configuration or behavior changed
