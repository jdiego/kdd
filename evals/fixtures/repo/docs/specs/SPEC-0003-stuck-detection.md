# SPEC-0003 — Detecção de jobs travados

**Status:** Approved
**Date:** 2026-07-02
**Areas:** batch
**Components:** api/apps/jobs, api/apps/pnp/tasks
**Related:** SPEC-0002
**Supersedes:** None
**Tracking:** PNP-CCV-SANDBOX/GestaoProjeto#1288

---

## Contexto

`reset_stuck_jobs` marca como `REVOKED` jobs ativos há mais de 30 minutos.
O `LockJanitor` então apaga os locks desse job.

## Decisão

Quando a task em voo descobre que seus locks sumiram (zero linhas `LOCKED`),
ela deve **encerrar silenciosamente** — early return, sem notificar o usuário.

Notificar falha nesse caminho geraria ruído: o job já foi revogado por decisão
do sistema, e o usuário não tomou nenhuma ação que justifique um alerta. O
silêncio é intencional.
