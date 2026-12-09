# SPEC-0006 — Homologação de microdados por área temática

**Status:** Approved
**Date:** 2026-07-28
**Areas:** homologation
**Components:** api/apps/censo/api, api/apps/censo/services/homologacao
**Related:** None
**Supersedes:** None
**Tracking:** None

---

## Contexto

O gestor de área temática precisa homologar microdados do seu eixo antes do
fechamento do ciclo. Hoje a homologação é global e feita só pelo gestor central.

## Decisão

Homologação passa a ser por área temática, com trilha de auditoria.

### Regras

1. `GestorAreaTematica` homologa apenas microdados do seu eixo.
2. Homologação é idempotente: rehomologar não cria novo registro.
3. Toda homologação grava `HomologacaoAuditoria` com autor, timestamp e escopo.
4. O fechamento do ciclo exige 100% das áreas homologadas.

## Verificação

Ciclo não fecha com área pendente; auditoria registra autor e escopo corretos.
