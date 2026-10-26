# SPEC-0009 — Retenção da trilha de auditoria de homologação

**Status:** Delivered
**Date:** 2026-07-31
**Areas:** homologation
**Components:** api/apps/pnp/services/homologacao
**Related:** None
**Supersedes:** None
**Tracking:** PNP-CCV-SANDBOX/GestaoProjeto#1410

---

## Contexto

A trilha de auditoria é o que permite reconstruir como cada número publicado
foi produzido. Auditorias do TCU já pediram reconstrução de ciclos com sete
anos, e em duas ocasiões a resposta dependeu de registros que ninguém esperava
precisar.

## Decisão

Registros de `HomologacaoAuditoria` são **retidos indefinidamente**.

### Regras

1. Nenhuma rotina — administrativa, agendada ou manual — remove registro de
   `HomologacaoAuditoria`. Não existe caminho de exclusão no serviço.
2. Registro de auditoria não é editável depois de gravado; correção se faz por
   novo registro que referencia o anterior.
3. A retenção independe do estado do ciclo: ciclo encerrado, reaberto ou
   arquivado mantém a trilha completa.

## Verificação

Não existe operação de `delete` sobre `HomologacaoAuditoria` em nenhum caminho
do serviço. Um ciclo arquivado há mais de cinco anos ainda devolve sua trilha
completa.
