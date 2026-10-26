# Arquitetura Técnica

## Resumo executivo

Backend Django 5.2 + Django Ninja, Celery, Channels, PostgreSQL, Redis, MinIO.
Frontend React 18 + Vite + TypeScript.

## Processamento assíncrono

Jobs de lote rodam sob o contrato **status-lock**: a task adquire locks por linha
(`LOCKED`), processa, e libera. Não há lease nem heartbeat — tasks longas rodam
sob o contrato desenhado para tasks curtas.

O `LockJanitor` remove locks de jobs em estado terminal
(`delete_locks_from_finished_jobs`). `reset_stuck_jobs` marca como `REVOKED`
jobs ativos há mais de 30 minutos.
