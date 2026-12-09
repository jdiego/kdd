# Expurgo de auditoria por prazo legal

**Data:** 2026-08-10
**Status:** aprovado na reunião de 09/08

## Contexto

O encarregado de dados apontou que a trilha de homologação guarda identificação
de servidor (nome, matrícula, e-mail institucional) por prazo indeterminado, e
que o inventário de tratamento declara cinco anos para esse dado.

## Decisão

Uma rotina mensal remove registros de `HomologacaoAuditoria` com mais de cinco
anos.

### Regras

1. Rotina agendada mensal apaga todo registro de `HomologacaoAuditoria` cuja
   data de gravação seja anterior a cinco anos da data de execução.
2. A remoção é definitiva: o registro sai da base, não é marcado como inativo.
3. A rotina roda independentemente do estado do ciclo a que o registro pertence.

## Verificação

Após a rodada mensal, nenhum registro de auditoria com mais de cinco anos
permanece na base.

## Componentes afetados

`api/apps/censo/services/homologacao`
