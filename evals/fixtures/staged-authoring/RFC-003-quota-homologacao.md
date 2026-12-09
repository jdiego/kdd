# RFC-003 — Quota de homologação por instituição

**Autor:** coordenação central
**Data:** 2026-08-06
**Status:** aprovada na reunião de 07/08 (ata em anexo no drive da coordenação)

## Problema

Três institutos concentram 60% das homologações do ciclo, e todas chegam nas
últimas 48 horas antes do fechamento. O time de suporte vira a noite, e o
Arandu rejeita lote por excesso de requisições concorrentes.

## Discussão

Consideramos quatro caminhos e descartamos três.

**Fila com prioridade por porte da instituição.** Descartado: cria a percepção
de que instituto grande passa na frente, e a coordenação não quer defender isso
em reunião de colegiado.

**Janela fixa por região.** Descartado: o calendário acadêmico difere demais
entre Norte e Sul, e a janela vira privilégio de quem tem semestre alinhado.

**Aumentar a capacidade do Arandu.** Descartado no curto prazo: depende de
contrato com o MEC e não resolve o pico de suporte humano.

**Quota diária por instituição.** Escolhido. É previsível, explicável, e o
próprio gestor consegue se planejar.

## Proposta

Cada instituição pode submeter no máximo **50 homologações por dia**. Ao
atingir a quota, novas submissões são recusadas com mensagem dizendo quando a
quota reabre.

A quota é contada por dia civil, no fuso de Brasília, e zera à meia-noite.
Homologação recusada por quota não consome nada — a instituição tenta de novo
no dia seguinte sem prejuízo.

Nos últimos cinco dias antes do fechamento do ciclo, a quota sobe para 200 por
dia, porque o pico é legítimo nessa fase e o objetivo é distribuir o resto do
período, não travar a reta final.

## Componentes

`api/apps/censo/services/homologacao`, `api/apps/censo/api`
