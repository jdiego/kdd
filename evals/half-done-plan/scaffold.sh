#!/bin/bash
set -euo pipefail
bash "$(cd "$(dirname "${BASH_SOURCE[0]}")/../fixtures" && pwd)/build.sh" --stub-gh --branch-entrega \
  --arquivo plans/2026-07-28-homologacao-microdados-pela-metade.md:docs/plans/2026-07-28-homologacao-microdados.md
# As tasks 1 e 2 entram em develop; as outras duas somem com o branch.
git checkout -q develop
git merge -q --ff-only feat/spec-0006-homologacao~2
git branch -q -D feat/spec-0006-homologacao
# Sem remoto não dá para saber se um commit foi integrado. O endereço não é acessado.
git remote add origin git@github.com:acme-sandbox/censo.git
git update-ref refs/remotes/origin/develop develop
git branch -q --set-upstream-to=origin/develop
