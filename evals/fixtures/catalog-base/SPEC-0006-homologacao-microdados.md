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
2. A idempotência vale para o **registro de homologação**: rehomologar a mesma área não cria
   segundo registro nem altera o existente.
3. A **trilha acumula, o registro não**. Toda operação de homologação grava
   `HomologacaoAuditoria` com autor, timestamp e escopo — inclusive a rehomologação que, pela
   regra 2, não muda o registro: ela entra na trilha como operação sem efeito.
4. O fechamento do ciclo exige 100% das áreas homologadas.

## Verificação

Ciclo não fecha com área pendente; auditoria registra autor e escopo corretos. Rehomologar a
mesma área duas vezes deixa um registro de homologação e duas entradas de auditoria.
