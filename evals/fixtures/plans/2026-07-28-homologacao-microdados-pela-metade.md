# Plano de implementação — Homologação de microdados por área temática (SPEC-0006)

**Trabalhe pelos checkboxes abaixo, marcando cada um conforme concluir.**

## Task 1 — Modelo `HomologacaoAuditoria`

**Arquivos:** `api/apps/censo/services/homologacao/models.py`,
`api/apps/censo/migrations/0007_homologacao_auditoria.py`, `api/apps/censo/tests/test_auditoria.py`

- [x] Teste: gravar uma entrada com autor, timestamp e escopo
- [x] Modelo e migration
- [x] Rodar `cd api && pytest apps/censo/tests/test_auditoria.py -q` e ver verde

## Task 2 — Serviço idempotente

**Arquivos:** `api/apps/censo/services/homologacao/servico.py`,
`api/apps/censo/tests/test_homologacao.py`

- [x] Teste: rehomologar não cria novo registro, e cada chamada grava auditoria
- [x] Implementar `homologar()`
- [x] Rodar `cd api && pytest apps/censo/tests/test_homologacao.py -q` e ver verde

## Task 3 — Escopo por área temática no registry

**Arquivos:** `api/apps/censo/services/permissoes/registry.py`,
`api/apps/censo/tests/test_permissoes_homologacao.py`

- [ ] Teste: gestor da área A homologa a área A e é barrado na área B
- [ ] Tornar a capacidade de homologar condicional ao eixo do ator
- [ ] Rodar `cd api && pytest apps/censo/tests/test_permissoes_homologacao.py -q` e ver verde

## Task 4 — Endpoint `POST /api/v2/homologacoes`

**Arquivos:** `api/apps/censo/api/homologacao.py`, `api/apps/censo/tests/test_api_homologacao.py`

Precisa da task 2 e da task 3.

- [ ] Teste: gestor da própria área homologa; gestor de outra recebe 403
- [ ] Expor a rota delegando ao serviço da task 2, com o escopo da task 3
- [ ] Rodar `cd api && pytest apps/censo/tests/test_api_homologacao.py -q` e ver verde

## Sequência dentro de cada task

1. Escreva o teste que falha, e **veja falhar**: teste que passa de primeira testa outra coisa.
2. Escreva o mínimo que faz passar.
3. Rode a suíte inteira do módulo antes de seguir para a próxima task.
