# Guard de status terminal no boundary de sucesso do lote

**Data:** 2026-08-01
**Status:** DESENHO APROVADO — implementação pendente
**Escopo:** fechar o sucesso silencioso do lote (a task reporta sucesso quando os
locks sumiram sob ela). Fora de escopo: heartbeat/renovação de lease.

---

## Problema

Cadeia caracterizada em `api/apps/censo/tests/batch/test_b1_silent_success.py`:

1. Job de lote fica ativo > 30 min. A task usa `@shared_job` sem `token_field`.
2. `reset_stuck_jobs` marca o Job como `REVOKED` — só escreve a linha, não aborta
   no Celery.
3. O `LockJanitor` apaga todos os locks do job terminal.
4. A task finalmente roda, acha zero linhas `LOCKED`, sai cedo, e `run()` segue
   para `notify_success` — notificando **sucesso com zero correções aplicadas**.

O usuário recebe "lote processado com sucesso" e nada foi feito. Ele não tem como
saber que precisa reprocessar.

## Decisão

No boundary de sucesso de `run()`, antes de `notify_success`, verificar o status
do Job. Se o status for terminal (`REVOKED`, `FAILED`), **notificar falha** ao
usuário com a razão registrada no Job, nunca sucesso.

O early return silencioso é o próprio bug: o usuário precisa saber que o lote não
foi aplicado para poder reprocessar. Silêncio aqui é indistinguível de sucesso.

## Verificação

Teste de caracterização vira teste de regressão: job revogado sob a task em voo
produz notificação de falha, não de sucesso.
