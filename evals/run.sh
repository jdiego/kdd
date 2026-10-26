#!/bin/bash
# Roda a suíte. Existe porque duas coisas não cabem no case.yaml:
#
# 1. O PATH. O `execution.env` só aceita chaves EVAL_*, então o stub do `gh` e do
#    `python3` tem de entrar pelo shell de quem roda. A entrada é RELATIVA de
#    propósito: o diretório da rodada é criado pelo runner e ninguém sabe o nome
#    antes. `.eval-bin` resolve a partir do cwd do agente, que é a raiz da fixture.
#
# 2. O juiz. O default é haiku, e a própria orientação de autoria do runner diz
#    que grader llm pede juiz de porte sonnet ou maior — juiz pequeno perde nuance.
#
# O `--ablation with-without` é o default quando o plugin resolve, e é o braço que
# eu não conseguia montar à mão: estacionar o plugin no meio de uma sessão não tira
# as skills da lista de um subagente.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
PATH=".eval-bin:$PATH" exec claude plugin eval \
  --scaffold \
  --judge-model sonnet \
  --no-publish \
  "$@" .
