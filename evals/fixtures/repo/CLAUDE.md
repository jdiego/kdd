# censo

Mono-repositório de orquestração. Submódulos: `api/` (censo-backend) e
`frontend/` (censo-frontend).

## Branches de integração
- superprojeto `censo` → `main`
- `api` → `develop`
- `frontend` → `develop`

## Verificação local
- api: `ruff check . && pytest --reuse-db -x`
- frontend: `pnpm lint && pnpm build`

## Knowledge-Driven Delivery

Issues live in `acme-sandbox/planejamento`, which holds no code.
Project configuration is in **`docs/kdd.md`**.
