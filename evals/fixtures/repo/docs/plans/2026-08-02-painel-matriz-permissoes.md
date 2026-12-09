# Painel de matriz de permissões — Plano de implementação

**Goal:** Expor a matriz papel × capacidade por API e renderizá-la em /admin/permissoes.

## Task 1: Serializador da matriz a partir do registry

**Files:**
- Create: `api/apps/censo/services/permissoes/matriz.py`
- Test: `api/apps/censo/tests/test_matriz_serializer.py`

- [ ] Teste que falha: registry com 2 papéis × 3 capacidades produz matriz 3×2
- [ ] Implementar o serializador
- [ ] Rodar `pytest api/apps/censo/tests/test_matriz_serializer.py -q`
- [ ] Commit

## Task 2: Endpoint GET /api/v2/permissoes/matriz

**Files:**
- Modify: `api/apps/censo/api/permissoes.py`
- Test: `api/apps/censo/tests/test_matriz_api.py`

- [ ] Teste que falha: endpoint devolve 200 para GestorCentral e 403 para os demais
- [ ] Implementar o endpoint com cache de 5 min
- [ ] Rodar `pytest api/apps/censo/tests/test_matriz_api.py -q`
- [ ] Commit

## Task 3: Client e tipos no frontend

**Files:**
- Create: `frontend/src/api/permissoes.ts`
- Test: `frontend/src/api/permissoes.test.ts`

- [ ] Teste que falha para o client tipado
- [ ] Implementar o client contra o contrato da Task 2
- [ ] Rodar `pnpm test permissoes`
- [ ] Commit

## Task 4: Tela /admin/permissoes

**Files:**
- Create: `frontend/src/routes/admin/permissoes.tsx`
- Test: `frontend/src/routes/admin/permissoes.test.tsx`

- [ ] Teste que falha: grade renderiza papéis nas colunas
- [ ] Implementar a tela com filtro, loading e erro
- [ ] Rodar `pnpm test permissoes`
- [ ] Commit
