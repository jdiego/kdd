# SPEC-0001 — Motor de resolução em lote

**Status:** Delivered
**Date:** 2026-05-28
**Areas:** resolution
**Components:** api/apps/pnp/services/resolution
**Related:** SPEC-0002
**Supersedes:** None
**Tracking:** PNP-CCV-SANDBOX/GestaoProjeto#1344

---

## Contexto

O motor de resolução aplica correções de inconsistências em lote.
Contrato: uma `Correction` produz `FieldChange`s em UMA linha alvo.
