# SPEC-0002 — Contrato de locks fenced para tasks de lote

**Status:** Delivered
**Date:** 2026-06-14
**Areas:** batch
**Components:** api/apps/pnp/tasks, api/apps/jobs
**Related:** SPEC-0001, SPEC-0003
**Supersedes:** None
**Tracking:** PNP-CCV-SANDBOX/GestaoProjeto#1201

---

## Contexto

Tasks curtas usam `@shared_job` com `token_field`, que dá lease e fencing.
Tasks longas de importação ainda rodam sem `token_field`.

## Decisão

O contrato fenced é obrigatório para tasks novas. As tasks longas existentes
ficam fora de escopo desta spec.
