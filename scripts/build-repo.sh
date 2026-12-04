#!/usr/bin/env bash
# Compila todos os pacotes de packages/ e monta o repositório pacman em repo/x86_64.
# Uso: scripts/build-repo.sh [--sign]   (--sign assina pacotes e banco com sua chave GPG)
set -euo pipefail
export PACKAGER="${PACKAGER:-Startraker Project <https://github.com/ugoneiva/startraker>}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REPO=$ROOT/repo/x86_64
SIGN=(); [[ ${1:-} == --sign ]] && SIGN=(--sign)
mkdir -p "$REPO"
for d in "$ROOT"/packages/*/; do
  echo "==> $(basename "$d")"
  ( cd "$d" && PKGDEST="$REPO" makepkg -f --nodeps --cleanbuild "${SIGN[@]}" )
done
cd "$REPO"
rm -f startraker.db* startraker.files*
repo-add "${SIGN[@]}" startraker.db.tar.zst ./*.pkg.tar.zst
echo "Repositório pronto em $REPO"
