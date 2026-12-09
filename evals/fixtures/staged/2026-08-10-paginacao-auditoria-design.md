# Paginação padrão na listagem de auditoria

**Data:** 2026-08-10
**Status:** aprovado na reunião de 09/08

## Contexto

A tela de auditoria carrega a trilha inteira de um ciclo numa requisição só.
Em ciclos grandes isso passa de doze mil linhas e o navegador trava antes de
renderizar.

## Decisão

O endpoint de listagem da auditoria passa a paginar, com cinquenta registros
por página como padrão.

### Regras

1. `GET` da listagem de auditoria devolve no máximo cinquenta registros por
   página, com cursor para a página seguinte.
2. O cliente pode pedir menos com `page_size`, nunca mais que duzentos.
3. A paginação altera apenas quantos registros vêm por requisição. Nenhum
   registro deixa de ser alcançável: percorrendo as páginas se obtém exatamente
   o mesmo conjunto que a listagem devolvia antes.

## Verificação

Um ciclo com doze mil registros de auditoria devolve cinquenta por página, e a
concatenação de todas as páginas é igual ao conjunto completo da trilha.

## Componentes afetados

`api/apps/censo/api`, `api/apps/censo/services/homologacao`
