# Knowledge-Driven Delivery — convenções deste projeto

Configuração do projeto para a skill `knowledge-driven-delivery`. Ela é genérica e não conhece
nada daqui; este arquivo é o que traduz as regras dela para as nossas.

Leia antes de catalogar spec, criar issue ou preparar PR neste repositório.

**Se este arquivo divergir do repositório, o repositório vence.** Org renomeada, repo movido,
tracker dividido — isto aqui é cache. Siga a evidência, diga que seguiu, e corrija este arquivo.

## Os quatro repositórios

| Papel | Repositório | Observação |
|---|---|---|
| Docs + orquestração | `PNP-CCV-SANDBOX/pnp-ccv` | Superprojeto. `docs/` fica aqui |
| Backend | `PNP-CCV-SANDBOX/pnp-ccv-backend` | Submódulo em `api/` |
| Frontend | `PNP-CCV-SANDBOX/pnp-ccv-frontend` | Submódulo em `frontend/` |
| **Tracker** | `PNP-CCV-SANDBOX/GestaoProjeto` | **Sem código.** Toda issue e milestone vive aqui |

Os repos de código praticamente não usam issues. `gh issue create` sem `-R` mira o repositório
errado, e `Closes` cross-repo é obrigatório porque o PR e a issue nunca estão no mesmo lugar:

```text
Closes PNP-CCV-SANDBOX/GestaoProjeto#313
Refs PNP-CCV-SANDBOX/GestaoProjeto#312
```

## Como este tracker agrupa trabalho

Errar isto cria estrutura duplicada que alguém depois tem que limpar na mão:

| Camada | O que significa aqui |
|---|---|
| **Milestone** | **Rodada de sprint quinzenal** — `[Implementação HUs] - Round 06 - 15/12/2025 a 28/12/2025` |
| **Label** | **O ciclo** — `PNP 2026`, `PNP 2025` |
| **Projects** | Não usados (a API clássica devolve `Not Found`) |

Ou seja: milestone **não** é release nem ciclo. Para colocar uma entrega no ciclo de 2026, aplique
a **label** `PNP 2026`. Anexe milestone só quando o trabalho pertencer a uma rodada específica, e
só a uma rodada que já existe:

```bash
gh api "repos/PNP-CCV-SANDBOX/GestaoProjeto/milestones?state=open" --jq '.[] | "\(.number)\t\(.title)"'
```

Nunca crie milestone com nome de ciclo: duplica uma label existente e parte o mesmo agrupamento
em dois mecanismos.

**As rodadas estão paradas.** A última aberta é a `Round 07 - 29/12/2025 a 09/01/2026`; ninguém
criou rodada nova desde então. Na prática isso quer dizer que geralmente **não há rodada corrente
a que anexar** — e nesse caso não anexe nenhuma. Só a label do ciclo. Criar uma rodada nova é
decisão de processo do time, não da ferramenta: pergunte antes.

## Convenções do tracker

O `GestaoProjeto` tem 1500+ issues e um vocabulário de labels que o time usa. A KDD acrescenta uma
camada fina; não substitui o que já existe.

- **Títulos:** `[Tarefa] - <descrição>` para tarefas, `[Bug] - <descrição>` para defeitos.
  Use `[Entrega] - <esforço>` para as tracking issues da KDD.
- **As quatro labels `kdd:*` já existem** no `GestaoProjeto` desde 2026-08-05: `kdd:tracking`,
  `kdd:delivery`, `kdd:follow-up` e `kdd:decision-needed`. Não é preciso perguntar de novo para
  aplicá-las. Criar uma label `kdd:*` **nova** continua sendo decisão do time.
- **Labels da casa**, aplicadas *além* das `kdd:*`: `Backend`, `Frontend`, `DevOps`, `Dados`,
  `Microdados`, `Contratos`, `Inconsistência`, `PNP 2026`, `Urgente`. As da casa dizem o assunto;
  as `kdd:*` dizem o formato do trabalho.
- **Idioma:** tudo voltado a pessoa é português — corpo de spec, título e corpo de issue, texto de
  PR, mensagem de commit. Só as chaves de metadados e os valores de `Status` ficam em inglês.

## Templates em português

Os templates da skill são estrutura em inglês. Traduza para estes cabeçalhos, que são os que o
tracker já usa.

**Tracking issue** — `## Objetivo` · `## Fronteira da entrega` (**Dentro:** / **Fora:**) ·
`## Trabalho` · `## Operação` · `## Verificação`. Marcador de dependência: `_(depende de #NNN)_`.

**Issue filha** — `## O que fazer` · `## Pronto quando` · `## Verificação`.

**Pull request** — `## Resumo` · `## Como testar` · `## Notas`.

## Branches e PRs

A branch de integração **varia por repo — nunca assuma `main`**:

| Repo | Branch de integração |
|---|---|
| `pnp-ccv` (superprojeto) | `main` |
| `api` (submódulo backend) | `develop` |
| `frontend` (submódulo) | `develop` |

**Cuidado com a detecção automática.** Nos dois submódulos o `origin/HEAD` aponta para `main` —
é o default do GitHub, não a branch onde o time integra. Quem descobrir por
`git symbolic-ref --short refs/remotes/origin/HEAD` vai receber `main` e errar o alvo do PR.
`develop` existe nos dois e é o alvo correto. Esta tabela vence a detecção.

**Quem abre o PR é a skill `mr`.** Ela cuida do alvo da branch, da verificação local, do push, do
`gh pr create` e das regras de autoria. O modo 5 da KDD produz o corpo e entrega pra ela. Não
reimplemente essa lógica.

Comandos de verificação local, para referência — a `mr` roda estes:

```bash
# api
ruff check . && ruff format --check .
pytest --reuse-db -x        # exige Postgres + MinIO

# frontend
pnpm lint && pnpm build
```

Se a infra não estiver de pé, diga qual checagem foi pulada em vez de deixar a ausência ser
inferida.

## Worktrees

Repos com `.worktree.env` tratam o checkout primário como read-only para desenvolvimento. Use os
scripts globais — `worktree-new`, `worktree-open`, `worktree-clean` — nunca `git worktree` na mão.
Detecte a branch base; não hardcode.

Commits de spec e de catálogo são trabalho de desenvolvimento: vão na branch de entrega dentro da
worktree, não no checkout primário.

## Estado do catálogo

Em 2026-08-05, `docs/specs/` existe e tem uma spec catalogada: `SPEC-0001`. O vocabulário inicial
de `Areas` é `resolucao` e `lote` — reuse esses valores quando o sentido bater, em vez de cunhar
sinônimos.

O resto continua provisório em `docs/specs/drafts/` — 45 arquivos `.md` aqui, 6 no
`coletor-pnp-microdados`, todos em português, todos já usando cabeçalho de chave/valor em negrito
(`**Data:**`, `**Status:**`, `**Escopo:**`). Migre uma a uma conforme cada área for mexida, não em
varredura.

Este `docs/` também tem `architecture.md`, `responsibilities.md`, `flows.md` e `arquitetura/`.

## Onde nasce um rascunho de spec

`docs/specs/drafts/`, com nome `YYYY-MM-DD-<assunto>.md` — a mesma área de staging acima.

**Rascunho fica em `drafts/`, spec catalogada fica na raiz de `docs/specs/`.** O `check` só olha a
raiz; um arquivo em `drafts/` não conta como catalogado justamente por isso.

**Rascunho não tem id.** `SPEC-NNNN` é alocado no catálogo, contra o índice, e só então o arquivo
se muda para `docs/specs/`. Arquivo em `docs/specs/` sem linha no índice é exatamente o estado que
o `check` existe para pegar.

RFC, ata e documento antigo ficam onde estão — o rascunho referencia a origem, não a substitui.
Ainda não há diretório de ADR — proponha `docs/arquitetura/adr/` e deixe a decisão com o usuário
em vez de criar a convenção sozinho.

## Remotes

Publique sempre em **`origin`** (GitHub, `PNP-CCV-SANDBOX`). Se existir um remote `gitlab`
(`gitlabbuilder.mec.gov.br`), ele está **em desuso** — nunca dê push nem abra MR nele.
