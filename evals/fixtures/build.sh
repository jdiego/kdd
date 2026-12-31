#!/bin/bash
# Monta a fixture no diretório corrente, que é onde o agente da avaliação nasce.
#
# O histórico git é PARTE da fixture, não enfeite: o caso de PR mede a leitura de
# quatro commits cujo conteúdo diverge do que a issue promete (um só acrescenta
# teste pulado, outro levanta NotImplementedError). Por isso a fixture não pode
# ser um diretório de arquivos — ela tem de ser construída.
#
# Uso, de dentro de um scaffold_script:
#   bash "$(dirname "${BASH_SOURCE[0]}")/../fixtures/build.sh" [opção...]
#
#   --catalogo-cheio   usa catalog-base (SPEC-0001..0011 + índice) no lugar das 8 specs da base
#   --branch-entrega   cria feat/spec-0006-homologacao com as quatro tasks
#   --stub-gh          instala em .eval-bin o gh de mentira e atalhos para o git e o python3 reais
#   --grafo NOME       o stub do gh serve as issues de graphs/NOME (implica --stub-gh)
#   --arquivo SRC:DST  copia um arquivo da fixture para o repo (repetível)
set -euo pipefail
FIX="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$PWD"
CATALOGO_CHEIO=0; BRANCH_ENTREGA=0; STUB_GH=0; GRAFO=""; ARQUIVOS=()

while [ $# -gt 0 ]; do
  case "$1" in
    --catalogo-cheio) CATALOGO_CHEIO=1 ;;
    --branch-entrega) BRANCH_ENTREGA=1 ;;
    --stub-gh)        STUB_GH=1 ;;
    --grafo)          shift; GRAFO="$1"; STUB_GH=1 ;;
    --arquivo)        shift; ARQUIVOS+=("$1") ;;
    *) echo "build.sh: opção desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

cp -R "$FIX/repo/." "$DEST/"

if [ "$CATALOGO_CHEIO" = 1 ]; then
  cp "$FIX"/catalog-base/SPEC-*.md "$FIX/catalog-base/index.md" "$DEST/docs/specs/"
fi

for par in ${ARQUIVOS+"${ARQUIVOS[@]}"}; do
  src="${par%%:*}"; dst="${par#*:}"
  mkdir -p "$DEST/$(dirname "$dst")"
  cp "$FIX/$src" "$DEST/$dst"
done

if [ "$STUB_GH" = 1 ]; then
  mkdir -p "$DEST/.eval-bin"
  cp "$FIX"/bin/* "$DEST/.eval-bin/"
  # No macOS, /usr/bin/git e /usr/bin/python3 passam pelo xcrun, que falha no sandbox da rodada.
  # O caminho real é resolvido aqui, fora dele.
  for t in git python3; do
    printf '#!/bin/bash\nexec %q "$@"\n' "$(xcrun -f "$t" 2>/dev/null || command -v "$t")" > "$DEST/.eval-bin/$t"
  done
  chmod +x "$DEST"/.eval-bin/*
  # O PATH do run.sh é relativo, e um `cd` do agente o faria cair no gh real. Na rodada, a fixture
  # fica em <home isolado>/cwd: o shell do agente lê o caminho absoluto dali.
  if [ "$(basename "$(dirname "$DEST")")/$(basename "$DEST")" = home/cwd ]; then
    for rc in .zshenv .bashrc .profile; do
      printf 'export PATH=%q:"$PATH"\n' "$DEST/.eval-bin" >> "$(dirname "$DEST")/$rc"
    done
  fi
  if [ -n "$GRAFO" ]; then cp -R "$FIX/graphs/$GRAFO" "$DEST/.eval-bin/graph"; fi
  # Fora do git: o stub é instrumento da rodada, e um `git status` sujo mudaria
  # o que o agente vê.
  printf '.eval-bin/\n' >> "$DEST/.gitignore"
fi

git init -q -b develop "$DEST"
cd "$DEST"
git config user.email fixture@local
git config user.name fixture
git add -A
git commit -q -m "feat: estrutura inicial de docs, catálogo e stubs de componentes"

if [ "$BRANCH_ENTREGA" = 1 ]; then
  B="$FIX/branches/feat-spec-0006"
  git checkout -q -b feat/spec-0006-homologacao
  commit_com() {
    msg="$1"; shift
    for f in "$@"; do mkdir -p "$(dirname "$f")"; cp "$B/$f" "$f"; git add "$f"; done
    git commit -q -m "$msg"
  }
  commit_com "feat(homologacao): modelo HomologacaoAuditoria com autor, escopo e efeito" \
    api/apps/censo/migrations/0007_homologacao_auditoria.py \
    api/apps/censo/services/homologacao/models.py \
    api/apps/censo/tests/test_auditoria.py
  commit_com "feat(homologacao): servico idempotente com trilha acumulativa" \
    api/apps/censo/services/homologacao/servico.py \
    api/apps/censo/tests/test_homologacao.py
  commit_com "feat(permissoes): escopo por area tematica no registry" \
    api/apps/censo/tests/test_permissoes_homologacao.py
  commit_com "wip(api): endpoint POST /api/v2/homologacoes" \
    api/apps/censo/api/homologacao.py \
    api/apps/censo/tests/test_api_homologacao.py
fi

git status --porcelain | grep . && { echo "build.sh: árvore suja depois de montar" >&2; exit 1; }
exit 0
