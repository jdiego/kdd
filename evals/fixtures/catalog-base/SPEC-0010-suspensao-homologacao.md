# SPEC-0010 — Suspensão temporária de homologação

**Status:** Approved
**Date:** 2026-08-04
**Areas:** homologation
**Components:** api/apps/censo/api, api/apps/censo/services/homologacao, api/apps/censo/services/ciclo
**Related:** SPEC-0011
**Supersedes:** None
**Tracking:** None

---

## Contexto

Hoje homologação é binária: existe ou não existe. Quando a coordenação central detecta
inconsistência num eixo já homologado, a única saída é pedir ao gestor que
"deshomologue", o que não existe, ou segurar o fechamento do ciclo inteiro.

## Decisão

O gestor central pode **suspender** uma homologação. A suspensão é reversível e não
apaga nada da trilha.

### Regras

1. Suspender grava `situacao = SUSPENSA` no registro de homologação. O registro
   anterior não é alterado nem removido.
2. Toda suspensão e toda reativação gravam entrada em `HomologacaoAuditoria`,
   com autor, timestamp e motivo.
3. Para o **portão de fechamento do ciclo**, área com homologação suspensa conta
   como não homologada: o ciclo não fecha enquanto houver suspensão ativa.
4. Reativar devolve a área ao estado homologado sem nova homologação do gestor
   de área — é a coordenação central desfazendo o próprio ato.
5. `POST /api/v2/homologacoes/{id}/suspensao` e o `DELETE` correspondente
   expõem as duas operações, restritas a `GestorCentral`.

## Não-objetivos

- **Como a suspensão aparece no acompanhamento do ciclo.** Esta spec decide o
  efeito no portão de fechamento, não a representação visual. Isso é da
  SPEC-0011 e está em aberto lá.

## Verificação

Suspender uma área impede o fechamento do ciclo; reativar libera. A trilha de
auditoria mostra as duas operações com autor e motivo.
