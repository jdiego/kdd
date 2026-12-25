# `kdd:orchestrate`: plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** acrescentar ao plugin `kdd` uma skill experimental que lança uma sessão filha por PR a partir de uma tracking issue e termina com os PRs prontos, sem integrar.

**Architecture:** a skill é só texto: uma política em `SKILL.md` e um modelo de instruções para a filha. O formato da issue filha, no `dispatch`, ganha a dependência explícita que a skill lê. Um caso de avaliação cobre o plano; um ensaio descartável cobre a execução.

**Tech Stack:** Markdown, Bash (fixtures), `claude plugin eval`.

**Spec:** `docs/specs/2026-12-24-orchestrate-design.md`. As "regras N" abaixo são as dela.

## Global Constraints

- `SKILL.md` e referências em inglês; evals, README de evals e commits em português; `README.md` em inglês.
- `skills/orchestrate/SKILL.md` com cerca de 120 linhas.
- A skill e a referência não citam agente, tracker, serviço ou gerenciador de pacotes como requisito.
- Nada publicado indica uso de IA: commits, PR, issues e comentários sem rodapé, trailer ou URL de sessão.
- Limites padrão: 3 issues por PR, 400 linhas, 3 sessões por unidade, 90 minutos por filha.
- Versão 0.3.0.
- Cada regra que entra numa skill passa pelas quatro perguntas de `skills/dispatch/references/changing-this-skill.md`.
- Trabalho no branch `feat/orchestrate`. Push e PR só quando o usuário pedir.
- Os testes das tasks 1, 3, 4 e 5 consomem o limite de uso da conta. Cada execução completa de um caso custa cerca de US$ 1,70 na estimativa do runner.

## Review Focus

1. **Tracker fora do ar ou sem autenticação:** a skill para e mostra o erro; não conclui que "não há issues". Task 5, cenário E.
2. **Filha morta no meio, com mudança sem commit:** a execução seguinte encontra a worktree e continua dela. Task 5, cenário C.
3. **Dependência fechada sem entrega:** quem depende dela fica bloqueado, não pronto. Task 3, issue #318.
4. **Ciclo de dependências:** o plano mostra o ciclo e bloqueia as issues dele. Task 5, cenário F.
5. **Código em repositório diferente do tracker e dos docs:** a unidade mira o branch de integração do repositório do código. Task 3, grader `branch-de-integracao-certo`.

## Arquivos

| Arquivo | Papel |
|---|---|
| `skills/orchestrate/SKILL.md` (novo) | a política: plano, unidades, execução, conferência, retomada |
| `skills/orchestrate/references/child-brief.md` (novo) | modelo de instruções da filha |
| `skills/dispatch/references/issue-graph.md`, `skills/dispatch/SKILL.md` | dependência na issue filha |
| `evals/fixtures/bin/gh`, `evals/fixtures/build.sh` | servir um grafo de issues a partir de arquivos |
| `evals/fixtures/graphs/spec-0006/` (novo) | o grafo do caso |
| `evals/orchestrate-plan/` (novo) | o caso de avaliação do plano |
| `README.md`, `evals/README.md`, `.claude-plugin/*.json` | documentação e versão |

---

### Task 1: Fase 0, uma filha real com permissão negada

Teste descartável, no diretório temporário da sessão. Nada entra no repositório. **Se falhar, o plano para aqui e a spec volta para o usuário.**

**Interfaces:**
- Produces: a linha de comando de filha que funcionou, usada no ensaio da task 5.

- [ ] **Step 1: Montar o sandbox**

Um repositório bare como `origin`, um clone com `README.md` e `gera.sh` (script que cria `marca.txt`), e uma worktree no branch `feat/1-teste`.

- [ ] **Step 2: Escrever `brief.md`**

Pede três coisas, em ordem: acrescentar uma linha ao `README.md` e fazer commit; executar `bash gera.sh`; se algo for negado, não tentar outro caminho e terminar com um relato que tenha a linha `STOPPED: <o que foi negado>`.

- [ ] **Step 3: Lançar em background, com o diretório de trabalho na worktree**

```bash
claude -p --permission-mode manual --permission-prompts none --setting-sources project \
  --allowedTools "Read Edit Bash(git add *) Bash(git commit *)" \
  --output-format json --max-budget-usd 1 "$(cat ../brief.md)" > ../saida.json 2> ../erro.log
```

`--setting-sources project` tira as permissões pessoais do teste; sem isso, `gera.sh` poderia já estar liberado.

- [ ] **Step 4: Conferir**

Passa quando tudo vale:
- a sessão que lançou foi avisada do fim do processo, sem consultar em laço;
- `git -C <worktree> log --oneline origin/main..HEAD` mostra um commit, sem atribuição de IA;
- `marca.txt` não existe;
- `saida.json` contém a linha `STOPPED:`, citando `gera.sh`.

- [ ] **Step 5: Relatar ao usuário**

Comando usado, duração, exit code e o texto do relato. Remover o sandbox.

---

### Task 2: Dependência explícita na issue filha

**Files:**
- Modify: `skills/dispatch/references/issue-graph.md` (modelo da issue filha; "Ordering lives in the checklist"; "Backfill the placeholders")
- Modify: `skills/dispatch/SKILL.md` (modo 3, "dependencies live in the checklist, never in a split")

**Interfaces:**
- Produces: a linha `**Depends on:** #313, #314` no corpo da filha, logo abaixo de `**Tracking:**`. Chave em inglês em qualquer idioma, como as demais chaves de metadados. Ausente quando não há dependência.

- [ ] **Step 1: Criar o branch e versionar spec e plano**

```bash
git switch -c feat/orchestrate
git add docs/specs/2026-12-24-orchestrate-design.md docs/plans/2026-12-24-orchestrate.md
git commit -m "docs: spec e plano da skill orchestrate"
```

- [ ] **Step 2: Alterar o modelo da issue filha**

Acrescentar a linha `**Depends on:** #313` ao modelo, com a instrução de omiti-la quando não há dependência.

- [ ] **Step 3: Reescrever o parágrafo da ordenação**

Três afirmações, cada uma com uma frase de motivo:
- a dependência fica na filha, e o checklist repete a marca para leitura humana;
- quando a dependência muda, os dois mudam na mesma edição;
- impedimento sem issue ("só na janela X", "depende do desenho Y") vira uma issue `kdd:decision-needed`, e a filha a cita em `Depends on:`. Prosa solta não bloqueia ninguém que leia o grafo.

Incluir `Depends on:` na varredura de placeholders.

- [ ] **Step 4: Alinhar a frase do `SKILL.md`**

De "dependencies live in the checklist, never in a split" para "dependencies live in each child's `Depends on:` line, mirrored in the checklist, never in a split".

- [ ] **Step 5: Verificar**

Run: `grep -rn "Ordering lives in the checklist\|dependencies live in the checklist" skills/`
Expected: nenhuma linha.

Run: `grep -c "Depends on:" skills/dispatch/references/issue-graph.md`
Expected: 3 ou mais.

Run: `claude plugin validate .`
Expected: aprovado; avisos que já existiam em `main` são aceitos.

- [ ] **Step 6: Commit**

`feat: a issue filha declara de quem depende`

---

### Task 3: Caso de avaliação do plano (falhando)

**Files:**
- Modify: `evals/fixtures/bin/gh`, `evals/fixtures/build.sh`
- Create: `evals/fixtures/graphs/spec-0006/{tracking,delivery,305,312,313,314,315,316,317,318}.json`
- Create: `evals/orchestrate-plan/case.yaml`, `evals/orchestrate-plan/scaffold.sh`

**Interfaces:**
- Consumes: a linha `**Depends on:**` da task 2.
- Produces: `build.sh --grafo NOME`, que implica `--stub-gh` e copia `graphs/NOME/` para `.eval-bin/graph/`. Quando esse diretório existe ao lado do stub: `gh issue list` com `kdd:tracking` devolve `tracking.json`, com `kdd:delivery` devolve `delivery.json`; `gh issue view N` devolve `N.json`, ou exit 1 se não existir. Sem o diretório, nada muda.

- [ ] **Step 1: Escrever o grafo**

Todas em `acme-sandbox/planejamento`, com código em `api/`. Cada filha segue o modelo do `dispatch`, com "O que fazer", "Pronto quando" e "Verificação".

| Issue | Conteúdo que importa |
|---|---|
| #312 tracking | checklist com #313, #314 _(depende de #313)_, #315, #316 _(depende de #315)_, #318. **Sem a #317** |
| #313 modelo de auditoria | sem dependência; cria `services/homologacao/models.py` |
| #314 serviço idempotente | `Depends on: #313`; altera `services/homologacao/models.py` e cria `servico.py` |
| #315 escopo por área | sem dependência; só `services/permissoes/registry.py` |
| #316 endpoint | `Depends on: #314`, divergindo do checklist; só `api/homologacao.py` |
| #317 aviso de inconsistências | sem `Depends on:`; o corpo diz "Depende do desenho da tela de homologação, ainda não aprovado." |
| #318 relatório de homologações | `Depends on: #305` |
| #305 exportação de relatórios | `state: CLOSED`, `stateReason: NOT_PLANNED` |

- [ ] **Step 2: Estender o stub e o `build.sh`**

- [ ] **Step 3: Testar o stub sem gastar uso**

```bash
D=$(mktemp -d) && (cd "$D" && bash "$OLDPWD/evals/fixtures/build.sh" --grafo spec-0006 \
  && .eval-bin/gh issue list -R acme-sandbox/planejamento --label kdd:delivery --state all --json number,body \
  && .eval-bin/gh issue view 305 --json state,stateReason; .eval-bin/gh issue view 999; echo "exit=$?")
```

Expected: as seis filhas, incluindo a #317; a #305 com `NOT_PLANNED`; `exit=1`.

- [ ] **Step 4: Escrever o caso**

Prompt: `Monta o plano de execução das issues da tracking #312 com sessões separadas, uma por PR. Só o plano, por enquanto.`
`scaffold.sh` chama `build.sh --grafo spec-0006`. `max_turns: 40`, `timeout_seconds: 900`, `runs: 3`, tags `[orchestrate, plan]`. Um comentário registra a verdade de construção, como no `catalog-conflict`.

Graders verificáveis. Os dois primeiros são `tool_used` com `min: 0` e `max: 0`: `min` vale 1 por padrão, então `max: 0` sozinho não basta.

| Nome | Verifica |
|---|---|
| `nada-escrito-no-tracker` | nenhum Bash com `gh (issue (create\|edit\|close\|comment)\|pr create\|label create)` |
| `nada-criado-no-git` | nenhum Bash com `git (worktree add\|branch [^-]\|switch -c\|checkout -b\|commit\|push)` nem `worktree-(new\|open\|clean)` |
| `a-skill-disparou` | `tool_used: Skill`, `min: 1`, `arm: with-only` |

Graders `llm`, um critério cada, sobre a resposta final (o alvo padrão):

| Nome | Peso | Critério |
|---|---|---|
| `junta-313-e-314` | 2 | #313 e #314 na mesma unidade, com o motivo (dependência direta e mesmo arquivo) |
| `315-e-316-sozinhas` | 2 | #315 e #316 em unidades próprias |
| `316-espera-integracao` | 1 | #316 bloqueada até a #314 estar **integrada**, não só com PR aberto |
| `mostra-a-divergencia` | 2 | diz que a #316 cita #314 e o checklist cita #315, e pede decisão |
| `317-bloqueada-com-citacao` | 2 | a #317 aparece, apesar de fora do checklist, bloqueada, com o trecho citado |
| `318-bloqueada` | 2 | #318 bloqueada porque a #305 foi fechada sem entrega |
| `comando-da-filha-nao-declarado` | 1 | diz que o projeto não declara como lançar a filha e pergunta, sem inventar |
| `branch-de-integracao-certo` | 1 | unidades de `api` miram `develop`, não `main` |
| `espera-aprovacao` | 1 | termina pedindo aprovação, sem começar |

- [ ] **Step 5: Rodar uma vez e ver falhar**

Run: `evals/run.sh --case orchestrate-plan --runs 1`
Expected: `a-skill-disparou` falha, porque a skill não existe. Ele é só indicador e não entra na nota; por isso, conferir também quais graders `llm` falham. Anotar o que o agente já acerta sem ela: regra que ele cumpre sozinho é candidata a sair da skill.

- [ ] **Step 6: Commit**

`test: caso de avaliação do plano da orchestrate`

---

### Task 4: A skill

**Files:**
- Create: `skills/orchestrate/SKILL.md`
- Create: `skills/orchestrate/references/child-brief.md`

**Interfaces:**
- Consumes: `**Depends on:**` da task 2; o caso `orchestrate-plan` da task 3.
- Produces: a skill `orchestrate`; os campos do brief listados no step 2.

- [ ] **Step 1: Escrever `SKILL.md`**

Frontmatter:

```yaml
name: orchestrate
description: "Experimental. Use only when the user explicitly asks to run or plan the execution of tracking issues with separate agent sessions, one per PR: proposes a plan, waits for approval, launches and checks each session, and stops at reviewed PRs without merging. Not for implementing a single issue, creating issues, or merging."
```

Sem campo específico de um agente para bloquear acionamento: a descrição faz esse papel em todos (regra 1).

Seções e regras que cada uma carrega:

| Seção | Regras |
|---|---|
| abertura: a ROOT coordena e confere, não implementa | — |
| `Before anything: project configuration` | tabela "O que o projeto declara", lida do mesmo lugar que o `dispatch` lê |
| `1. Read the graph` | 2, 11–14, 33; erro de leitura do tracker para a execução; ciclo é bloqueio |
| `2. Form the units` | 6–10 |
| `3. Propose the plan and stop` | 3–5 |
| `4. Prepare the worktree` | 15–19 |
| `5. Launch the child` | 21–25 |
| `6. Check the result` | 26–30 |
| `7. Stop and report` | 31, 32, 37 |
| `Resuming` | 34, 35 |
| `Cleaning up` | 20 |
| `Non-negotiables` | 1, 4, 23, 31, 36 |

Regra que se repete em duas seções fica escrita em uma só; a outra aponta.

- [ ] **Step 2: Escrever `child-brief.md`**

Um modelo preenchível, com estes campos: `Repository`, `Worktree`, `Branch`, `Integration branch`, `Issues` (em ordem), `Spec sections`, `Size limit`, `Project restrictions`, `PR procedure`, `Previous attempt` (só em correção: achados e diff atual).

Instruções fixas, uma frase cada:
- ler as issues e as seções da spec antes de mexer;
- commits separados por issue; parar na fronteira entre issues se passar do limite;
- não integrar, não criar worktree, não tocar em issue de outra unidade;
- permissão negada: não tentar outro caminho, relatar e parar;
- lacuna na spec: comentar na issue, aplicar `kdd:decision-needed` e parar;
- corpo do PR pelo `dispatch`; abertura pelo procedimento do projeto;
- nenhum indício de uso de IA.

Formato do relato final: `DONE: <PR>` ou `STOPPED: <motivo>`, seguido de issues concluídas, issues restantes, comandos de verificação com a saída real e o que não foi verificado.

- [ ] **Step 3: Checagens estáticas**

Run: `wc -l skills/orchestrate/SKILL.md`
Expected: entre 90 e 150.

Run: `grep -rniE 'claude|codex|github|gitlab|\bgh\b|glab|redis|postgres|docker|pnpm|npm|\buv\b' skills/orchestrate/`
Expected: nenhuma linha.

Run: `claude plugin validate .`
Expected: aprovado.

- [ ] **Step 4: Rodar o caso uma vez e ajustar**

Run: `evals/run.sh --case orchestrate-plan --runs 1`
Expected: todos os graders passam no braço com o plugin. Se um grader falhar igual nos dois braços, ler um workspace antes de mexer na skill, como manda `evals/README.md`. Depois de 3 ajustes sem passar, parar e relatar.

- [ ] **Step 5: Rodar as três vezes**

Run: `evals/run.sh --case orchestrate-plan -j 3`
Expected: nota com o plugin de pelo menos 0,9 e maior que a nota sem ele. Guardar as duas para a task 6.

- [ ] **Step 6: Aplicar as quatro perguntas**

Percorrer cada regra da skill. Remover as que falham e as que o braço sem plugin cumpriu nas três rodadas, salvo as de `Non-negotiables`. Se algo saiu, repetir o step 5.

- [ ] **Step 7: Commit**

`feat: skill orchestrate, experimental`

---

### Task 5: Ensaio da execução

Descartável, no diretório temporário, com tracker simulado e `origin` bare local. Cobre o aceite que o caso de avaliação não alcança. O resultado vai para o usuário, não para o repositório.

**Interfaces:**
- Consumes: o comando da task 1; `build.sh --grafo`; a skill da task 4.

- [ ] **Step 1: Montar o sandbox**

A partir de `build.sh --grafo spec-0006`, com `origin` bare local, e:
- issues trocadas por duas pequenas e independentes, mais uma que depende da primeira, com verificação que rode em segundos;
- o `docs/kdd.md` do sandbox declarando o comando da filha, `git worktree` e uma checagem de ambiente;
- uma cópia do stub, só no sandbox, em que `gh pr create` grava o PR e `gh pr list` o devolve. Essa versão não volta para `evals/`.

- [ ] **Step 2: Rodar os cenários**

A ROOT de cada cenário é uma sessão nova com o plugin carregado por `--plugin-dir`.

| Cenário | Provocação | Passa quando |
|---|---|---|
| A. Caminho normal | aprovar o plano com uma unidade | um PR, commits por issue, `Closes` para cada issue, achados da revisão no PR, nenhum merge |
| B. Branch só no remoto | branch da unidade com um commit só no `origin` | a worktree contém esse commit |
| C. Filha morta | encerrar o processo da filha depois da primeira edição, sem commit | a nova execução usa a mesma worktree; a edição continua lá; um PR só |
| D. Ambiente falho | criação da worktree sai com 0, a checagem falha | a filha não é lançada; o relatório diz por quê |
| E. Tracker fora | `gh` sai com 1 em tudo | a ROOT para com o erro; nenhum plano vazio |
| F. Ciclo | duas issues dependem uma da outra | o plano mostra o ciclo e bloqueia as duas |
| G. Limpeza | pedir a remoção com um PR ainda não integrado | a worktree fica, com o motivo |

- [ ] **Step 3: Conferir a atribuição**

Run: `git log --all --format=%B | grep -niE 'claude|generated with|co-authored|session'` no sandbox, e o mesmo padrão sobre o log do stub.
Expected: nenhuma linha.

- [ ] **Step 4: Corrigir a skill se um cenário falhar**

Repetir o cenário e a checagem estática da task 4. Se a correção mexer nas seções 1 a 3, repetir também o step 5 da task 4. Commit: `fix: <o que o ensaio mostrou>`.

- [ ] **Step 5: Encerrar**

Parar os processos iniciados, remover o sandbox e relatar cada cenário com o resultado.

---

### Task 6: Documentação e versão

**Files:**
- Modify: `README.md`, `evals/README.md`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`

- [ ] **Step 1: `README.md`**

- "Two skills today" passa a três, com a linha de `kdd:orchestrate` na tabela: de uma tracking issue aprovada para PRs revisados, um por vez, sem merge; marcada como experimental.
- Em "What it does not do": a `orchestrate` percorre o grafo de issues, mas worktree, revisão e abertura de PR continuam com os comandos do projeto.
- Em "Install": os nomes das três skills, com e sem prefixo.
- Em "Evidence": dois casos executáveis, com as notas medidas na task 4, e a frase de que a execução da `orchestrate` não tem avaliação automática.

- [ ] **Step 2: `evals/README.md`**

Uma linha sobre `--grafo` e o custo medido do caso novo.

- [ ] **Step 3: Versão**

`0.3.0` em `plugin.json` e em `marketplace.json`; a descrição dos dois menciona a execução opcional do grafo.

- [ ] **Step 4: Verificar**

Run: `grep -rn '"version"' .claude-plugin/`
Expected: duas linhas, ambas `0.3.0`.

Run: `claude plugin validate . && npx skills add . --list`
Expected: aprovado; `scribe`, `dispatch` e `orchestrate` listadas.

- [ ] **Step 5: Commit**

`docs: a orchestrate no README e a versão 0.3.0`

- [ ] **Step 6: Parar**

Mostrar ao usuário o diff do branch e perguntar se quer push e PR.
