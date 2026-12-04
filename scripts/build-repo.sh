#!/usr/bin/env bash
# Compila todos os pacotes de packages/ e monta o repositório pacman em repo/x86_64.
# Uso: scripts/build-repo.sh [--sign]
#   --sign (ou a variável GPGKEY definida) assina pacotes e banco com a chave GPGKEY.
#   No GitHub Actions a chave vem da secret GPG_SIGNING_KEY.
set -euo pipefail
export PACKAGER="${PACKAGER:-Startraker Project <https://github.com/ugoneiva/startraker>}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REPO=$ROOT/repo/x86_64
SIGN=(); [[ ${1:-} == --sign || -n ${GPGKEY:-} ]] && SIGN=(--sign)
(( ${#SIGN[@]} )) && echo "==> Assinando com a chave ${GPGKEY:-padrão do gpg}"
# recompila tudo do zero: remove versões antigas para o banco não misturar
rm -rf "$REPO"
mkdir -p "$REPO"
for d in "$ROOT"/packages/*/; do
  echo "==> $(basename "$d")"
  ( cd "$d" && PKGDEST="$REPO" makepkg -f --nodeps --cleanbuild "${SIGN[@]}" )
done
cd "$REPO"
repo-add "${SIGN[@]}" ${GPGKEY:+--key "$GPGKEY"} startraker.db.tar.zst ./*.pkg.tar.zst
echo "Repositório pronto em $REPO"
