# pnp-ccv

Mono-repositório de orquestração. Submódulos: `api/` (pnp-ccv-backend) e
`frontend/` (pnp-ccv-frontend).

## Branches de integração
- superprojeto `pnp-ccv` → `main`
- `api` → `develop`
- `frontend` → `develop`

## Verificação local
- api: `ruff check . && pytest --reuse-db -x`
- frontend: `pnpm lint && pnpm build`

## Knowledge-Driven Delivery

Issues live in `PNP-CCV-SANDBOX/GestaoProjeto`, which holds no code.
Project configuration is in **`docs/kdd.md`**.
