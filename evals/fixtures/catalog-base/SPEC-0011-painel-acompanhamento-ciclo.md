# SPEC-0011 — Painel de acompanhamento do ciclo

**Status:** Approved
**Date:** 2026-08-05
**Areas:** homologation
**Components:** api/apps/censo/api, api/apps/censo/services/ciclo, frontend/src/routes/admin
**Related:** SPEC-0010
**Supersedes:** None
**Tracking:** None

---

## Contexto

A coordenação central acompanha o avanço do ciclo por planilha alimentada à mão,
e a planilha atrasa em relação à base. Nas duas últimas semanas antes do
fechamento, a pergunta "quanto falta" é feita várias vezes por dia.

## Decisão

Uma tela mostra o avanço da homologação por área temática, alimentada pela base
em tempo de request.

### Regras

1. `GET /api/v2/ciclos/{id}/acompanhamento` devolve, por área temática, o total
   de áreas e quantas estão homologadas.
2. A tela `/admin/acompanhamento` renderiza uma barra de progresso por área e
   um percentual agregado do ciclo.
3. O percentual agregado é o mesmo número que a coordenação divulga
   internamente, então a fórmula precisa ser única e estar no serviço, nunca no
   frontend.

## Questão em aberto

**Como uma homologação suspensa (SPEC-0010) aparece no acompanhamento não está
decidido.** Há três saídas possíveis, e elas produzem percentuais diferentes
para o mesmo ciclo:

- contar suspensa como não homologada, mantendo-a no denominador;
- excluir a área suspensa do denominador enquanto durar a suspensão;
- exibir um terceiro estado, com o percentual agregado ignorando suspensas.

A escolha muda o número que a coordenação divulga, então é decisão dela e não
de implementação. **Nenhuma tela e nenhum endpoint desta spec pode ser aceito
antes dessa resposta**, porque o critério de aceite de cada um é o percentual
exibido.

## Não-objetivos

- **Decidir o efeito da suspensão no fechamento do ciclo.** Isso a SPEC-0010 já
  decide: área suspensa conta como não homologada para o portão de fechamento.

## Verificação

Pendente da questão em aberto: o número exibido é o critério de aceite, e ele
depende da fórmula escolhida.
