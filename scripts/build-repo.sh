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
RELEASE=https://github.com/ugoneiva/startraker/releases/download/repo
# chaveiro temporário só com a chave pública do projeto, para conferir o que vem do CI
KEYRING=$(mktemp --suffix=.gpg); trap 'rm -f "$KEYRING"' EXIT
gpg --dearmor < "$ROOT/docs/startraker-chave-publica.asc" > "$KEYRING"
for d in "$ROOT"/packages/*/; do
  echo "==> $(basename "$d")"
  # pacotes marcados com .compilar-no-ci (ex.: Pamac, que precisa da libpamac instalada para compilar)
  # são compilados só no GitHub Actions; fora dele, baixa a versão já publicada e assinada
  if [[ -f $d/.compilar-no-ci && ${GITHUB_ACTIONS:-} != true ]]; then
    while read -r f; do
      n=$(basename "$f")
      curl -fsSL -o "$REPO/$n" "$RELEASE/$n" && curl -fsSL -o "$REPO/$n.sig" "$RELEASE/$n.sig" ||
        { echo "ERRO: $n ainda não está publicado. Faça push e espere o CI (Repositório pacman)." >&2; exit 1; }
      gpgv --keyring "$KEYRING" "$REPO/$n.sig" "$REPO/$n" 2>/dev/null ||
        { rm -f "$REPO/$n" "$REPO/$n.sig"; echo "ERRO: assinatura inválida em $n (baixado do CI)" >&2; exit 1; }
      echo "    baixado do CI e assinatura conferida: $n"
    done < <(cd "$d" && PKGDEST=/tmp makepkg --packagelist)
    continue
  fi
  ( cd "$d" && PKGDEST="$REPO" makepkg -f --nodeps --cleanbuild "${SIGN[@]}" )
done
cd "$REPO"
repo-add "${SIGN[@]}" ${GPGKEY:+--key "$GPGKEY"} startraker.db.tar.zst ./*.pkg.tar.zst
echo "Repositório pronto em $REPO"
