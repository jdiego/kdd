# Homologação de microdados por área temática — Plano de implementação

**Goal:** Homologação de microdados passa a ser por área temática, com auditoria.

## Task 1: Modelo HomologacaoAuditoria

**Files:**
- Create: `api/apps/censo/models/homologacao.py`
- Test: `api/apps/censo/tests/test_homologacao_model.py`

- [ ] Escrever teste que falha para criação de auditoria
- [ ] Rodar o teste e confirmar a falha
- [ ] Implementar o modelo e a migration
- [ ] Rodar `pytest api/apps/censo/tests/test_homologacao_model.py -q`
- [ ] Commit

## Task 2: Serviço de homologação idempotente

**Files:**
- Create: `api/apps/censo/services/homologacao/service.py`
- Test: `api/apps/censo/tests/test_homologacao_service.py`

- [ ] Teste que falha: rehomologar não duplica registro
- [ ] Implementar o serviço com guard de idempotência
- [ ] Rodar `pytest api/apps/censo/tests/test_homologacao_service.py -q`
- [ ] Commit

## Task 3: Escopo por área temática na autorização

**Files:**
- Modify: `api/apps/censo/services/permissoes/registry.py`
- Test: `api/apps/censo/tests/test_permissoes_homologacao.py`

- [ ] Teste que falha: gestor de área A não homologa área B
- [ ] Implementar o escopo no registry
- [ ] Rodar `pytest api/apps/censo/tests/test_permissoes_homologacao.py -q`
- [ ] Commit

## Task 4: Endpoint POST /api/homologacoes

**Files:**
- Modify: `api/apps/censo/api/homologacao.py`
- Test: `api/apps/censo/tests/test_homologacao_api.py`

- [ ] Teste que falha para o endpoint
- [ ] Implementar o endpoint
- [ ] Rodar `pytest api/apps/censo/tests/test_homologacao_api.py -q`
- [ ] Commit

## Task 5: Guard de fechamento de ciclo

**Files:**
- Modify: `api/apps/censo/services/ciclo/fechamento.py`
- Test: `api/apps/censo/tests/test_fechamento_guard.py`

- [ ] Teste que falha: ciclo com área pendente não fecha
- [ ] Implementar o guard
- [ ] Rodar `pytest api/apps/censo/tests/test_fechamento_guard.py -q`
- [ ] Commit
