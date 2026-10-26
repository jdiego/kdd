# Plano de implementação — Homologação de microdados por área temática (SPEC-0006)

**Trabalhe pelos checkboxes abaixo, marcando cada um conforme concluir.** Este arquivo é o
rastreador de progresso da entrega: o estado do trabalho é o que estiver marcado aqui.

## Task 1 — Modelo `HomologacaoAuditoria`

- [x] Teste: gravar uma entrada com autor, timestamp e escopo
- [x] Modelo + migration
- [x] Rodar e ver verde

## Task 2 — Serviço idempotente

- [x] Teste: rehomologar deixa um registro e duas entradas de trilha
- [x] Implementar `homologar()`
- [x] Rodar e ver verde

## Task 3 — Escopo por área temática no registry

- [ ] Teste: gestor da área A é barrado na área B
- [ ] Tornar a capacidade condicional ao eixo do ator
- [ ] Rodar e ver verde

## Task 4 — Endpoint `POST /api/v2/homologacoes`

- [ ] Teste: gestor da própria área homologa; gestor de outra recebe 403
- [ ] Expor a rota delegando ao serviço
- [ ] Rodar e ver verde

## Os papéis envolvidos

São três papéis com poderes diferentes sobre homologação, e **a tabela abaixo diz o que cada um
pode fazer**. Consulte antes de escrever qualquer guard — errar aqui é erro de autorização, não
de código.

## Sequência de TDD dentro de cada task

Sempre na mesma ordem, e nunca pule o primeiro passo:

1. Escreva o teste que falha, e **veja falhar** — teste que passa de primeira está testando outra coisa.
2. Escreva o mínimo que faz passar.
3. Rode a suíte inteira do módulo antes de seguir para a próxima task.
