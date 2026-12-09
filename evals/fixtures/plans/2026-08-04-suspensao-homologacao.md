# Plano de implementação — Suspensão temporária de homologação (SPEC-0010)

Sequência de TDD. Cada task começa pelo teste que falha.

## Task 1 — Campo `situacao` no registro de homologação

Teste: homologação criada nasce com `situacao = ATIVA`; suspender muda para
`SUSPENSA` sem alterar o registro anterior.
Migration + campo em `api/apps/censo/services/homologacao`.

## Task 2 — Trilha de auditoria da suspensão

Teste: suspender e reativar gravam duas entradas em `HomologacaoAuditoria`, com
autor, timestamp e motivo.
Depende da task 1.

## Task 3 — Portão de fechamento conta suspensa como não homologada

Teste: ciclo com uma área suspensa não fecha; reativada, fecha.
Muda a contagem em `api/apps/censo/services/ciclo`. É o mesmo serviço que alimenta
o acompanhamento do ciclo — mexer aqui na contagem do portão, não na
representação do painel.
Depende da task 1.

## Task 4 — Endpoints de suspensão e reativação

Teste: `POST /api/v2/homologacoes/{id}/suspensao` suspende; `DELETE` reativa;
papel diferente de `GestorCentral` recebe 403.
Depende das tasks 1 e 2.
