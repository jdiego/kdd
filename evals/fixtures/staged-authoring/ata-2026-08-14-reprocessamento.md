# Ata — reunião de 14/08/2026

Presentes: coordenação central, líder técnico, gestor de dados.

## Assunto: reprocessar lote já concluído

Hoje um lote concluído é final. Quando o gestor descobre erro na origem, a
única saída é abrir chamado e alguém rodar SQL na mão — aconteceu quatro vezes
neste ciclo.

**Decidido:** o gestor central pode reprocessar um lote já concluído. O
reprocessamento reexecuta as mesmas correções sobre os dados atuais da origem
e substitui o resultado anterior.

O gestor de área **não** pode reprocessar; é operação da coordenação central.

Reprocessamento gera nova entrada na trilha do lote, com autor e horário, para
que a coordenação consiga explicar por que um número mudou entre duas consultas.

**Não fechado na reunião:** o que acontece com um lote que está sendo
reprocessado quando o ciclo fecha no meio da operação. O líder técnico levantou,
ninguém tinha resposta, e ficou para a próxima. Vale checar com a SPEC-0008
antes de decidir.

Próxima reunião: 21/08.
