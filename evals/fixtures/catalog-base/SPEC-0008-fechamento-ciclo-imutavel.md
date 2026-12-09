# SPEC-0008 — Imutabilidade após o fechamento do ciclo

**Status:** Delivered
**Date:** 2026-07-30
**Areas:** homologation
**Components:** api/apps/censo/services/ciclo
**Related:** None
**Supersedes:** None
**Tracking:** acme-sandbox/planejamento#1402

---

## Contexto

O fechamento do ciclo é o marco que congela a base para publicação. A partir
dele, o MEC passa a citar os números publicados.

## Decisão

Depois que o ciclo é fechado, **nenhum registro de homologação pode ser
alterado ou removido** — nem por gestor central, nem por rotina administrativa.
Correção pós-fechamento só existe por reabertura formal do ciclo, que é um
procedimento auditado e fora do escopo desta spec.

A imutabilidade é o que permite reproduzir qualquer número publicado a partir
da auditoria. Se a homologação pudesse ser desfeita, a trilha deixaria de
sustentar o dado publicado.
