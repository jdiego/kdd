# Notas da implementação — homologação por área temática

Rabiscos do dia. Nada disso está documentado em lugar nenhum.

## 1. O bloqueio por inconsistência não é por área, é por instituição

A spec diz "área com inconsistências abertas". No banco, `Inconsistencia` referencia
`Instituicao`, não `AreaTematica` — não existe caminho de uma para a outra sem passar
por `Ciclo`. Do jeito que a regra 5 está escrita, ela não é implementável: falta
decidir se "área com inconsistências" quer dizer a instituição inteira ou só as linhas
daquele eixo.

## 2. Escolhi guardar a justificativa no próprio registro de auditoria

Considerei três lugares: coluna em `HomologacaoAuditoria`, tabela própria
`JustificativaHomologacao`, e campo JSON em `Homologacao`. Fui na coluna: a trilha já
é append-only pela SPEC-0009, então a justificativa herda a retenção de graça, e
consultar as duas coisas juntas é o caso comum. O custo é que justificativa longa
infla a tabela mais quente do módulo, e mudar de ideia depois exige migração de dados,
não só de schema.

## 3. A homologação passou a segurar lock por até 40 segundos

Antes era instantânea. Agora valida inconsistências antes de gravar, e essa validação
varre as linhas da instituição. Em instituição grande deu 38s no pior caso do ciclo
2025. Quem estiver de plantão precisa saber: se o lote travar durante a janela de
homologação, é isso, e o lock solta sozinho. Matar o worker deixa a área num estado
onde o gestor vê "homologando" e não consegue tentar de novo por 5 minutos.

## 4. O nome do parâmetro no serviço ficou `motivo` e na API `justificativa`

Ficou inconsistente porque escrevi o serviço antes de a API existir. Funciona.
Ninguém além de mim vai ler os dois no mesmo dia.

## 5. Falta o endpoint de consulta da trilha por área

A tela do gestor mostra só o estado atual. Ver o histórico exige ir no banco. Não era
escopo desta entrega e ninguém pediu ainda, mas alguém vai pedir. O caminho é claro:
`GET /api/v2/homologacoes/{area}/auditoria`, paginado como a SPEC-0012 define.

## 6. Não sei o que fazer quando a instituição é fundida no meio do ciclo

Aconteceu duas vezes em 2024. A trilha da instituição extinta continua existindo, mas
a área temática dela passa a pertencer à sucessora. Se o gestor da sucessora
rehomologar, a trilha fica com duas instituições no mesmo eixo. Isso muda o número que
o MEC publica, então não é decisão de implementação.
