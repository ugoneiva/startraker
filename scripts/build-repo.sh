#!/usr/bin/env bash
# Monta o repositório pacman do Startraker em repo/x86_64.
# Uso: scripts/build-repo.sh [--sign] [--tudo]
#   --sign (ou a variável GPGKEY definida) assina pacotes e banco com a chave GPGKEY.
#   --tudo recompila todos os pacotes, mesmo os que não mudaram.
#   No GitHub Actions a chave vem da secret GPG_SIGNING_KEY.
#
# Um pacote só é recompilado quando a RECEITA dele muda (o conteúdo da pasta packages/<nome>, medido
# pelo hash git da pasta). Se não mudou, reaproveita o arquivo já publicado na release "repo" (conferido
# com GPG). Recompilar com o mesmo número de versão gera um arquivo diferente com o mesmo nome, e o pacman
# de quem já tinha a cópia antiga no cache acusa "corrupted". Por isso, se a receita mudou e a versão não:
#   - no CI: erro (suba pkgver ou pkgrel);
#   - na sua máquina: compila mesmo assim, só para teste, com um aviso.
set -euo pipefail
export PACKAGER="${PACKAGER:-Startraker Project <https://github.com/ugoneiva/startraker>}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REPO=$ROOT/repo/x86_64
RELEASE=https://github.com/ugoneiva/startraker/releases/download/repo
MANIFESTO=startraker-fontes.txt          # "pasta hash-da-receita arquivo1,arquivo2" por pacote
CI=0; [[ ${GITHUB_ACTIONS:-} == true ]] && CI=1
SIGN=(); TUDO=0
for a in "$@"; do case $a in --sign) SIGN=(--sign) ;; --tudo) TUDO=1 ;; *) echo "opção desconhecida: $a" >&2; exit 2 ;; esac; done
[[ -n ${GPGKEY:-} ]] && SIGN=(--sign)
(( ${#SIGN[@]} )) && echo "==> Assinando com a chave ${GPGKEY:-padrão do gpg}"

rm -rf "$REPO"; mkdir -p "$REPO"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
# chaveiro só com a chave pública do projeto, para conferir o que vem da release
gpg --dearmor < "$ROOT/docs/startraker-chave-publica.asc" > "$TMP/chave.gpg"
curl -fsSL -o "$TMP/publicado.txt" "$RELEASE/$MANIFESTO" 2>/dev/null || : > "$TMP/publicado.txt"
: > "$REPO/$MANIFESTO"; : > "$REPO/.reaproveitados"

hash_receita() {   # hash git da pasta como está no disco (inclui mudanças ainda não commitadas)
  local idx="$TMP/idx"; rm -f "$idx"
  GIT_INDEX_FILE=$idx git -C "$ROOT" add -A -- "packages/$1" 2>/dev/null &&
    GIT_INDEX_FILE=$idx git -C "$ROOT" write-tree --prefix="packages/$1/" 2>/dev/null || echo sem-git
}

baixar() {         # baixa da release e confere a assinatura
  local n=$1
  local u
  for u in "$n" "$n.sig"; do   # a CDN do GitHub às vezes responde 404 logo após trocar um arquivo: tenta 3 vezes
    curl -fsSL --retry 3 --retry-all-errors --retry-delay 5 -o "$REPO/$u" "$RELEASE/$u" ||
      { echo "    falhou: $RELEASE/$u" >&2; return 1; }
  done
  gpgv --keyring "$TMP/chave.gpg" "$REPO/$n.sig" "$REPO/$n" 2>/dev/null ||
    { rm -f "$REPO/$n" "$REPO/$n.sig"; echo "ERRO: assinatura inválida em $n" >&2; exit 1; }
}

for d in "$ROOT"/packages/*/; do
  nome=$(basename "$d")
  hash=$(hash_receita "$nome")
  arquivos=$(cd "$d" && PKGDEST=/tmp makepkg --packagelist | xargs -n1 basename | paste -sd,)
  pub=$(awk -v n="$nome" '$1==n' "$TMP/publicado.txt")
  pub_hash=$(cut -d' ' -f2 <<<"$pub"); pub_arqs=$(cut -d' ' -f3 <<<"$pub")
  echo "$nome $hash $arquivos" >> "$REPO/$MANIFESTO"

  if (( ! TUDO )) && [[ $hash != sem-git && $hash == "$pub_hash" && $arquivos == "$pub_arqs" ]]; then
    ok=1
    for n in ${arquivos//,/ }; do baixar "$n" || { ok=0; break; }; done
    if (( ok )); then
      echo "==> $nome: sem mudanças, reaproveitado da release (${arquivos//,/ })"
      tr ',' '\n' <<<"$arquivos" | sed 'p;s/$/.sig/' >> "$REPO/.reaproveitados"
      continue
    fi
    echo "==> $nome: não deu para baixar da release; compilando"
  elif [[ -n $pub_hash && $hash != "$pub_hash" && $arquivos == "$pub_arqs" ]]; then
    msg="$nome mudou, mas a versão continua ${arquivos} — suba pkgver ou pkgrel em packages/$nome/PKGBUILD"
    if (( CI )); then echo "ERRO: $msg" >&2; exit 1; fi
    echo "AVISO: $msg (compilando só para teste local)"
  fi

  if [[ -f $d/.compilar-no-ci ]] && (( ! CI )); then
    # ex.: Pamac, que precisa da libpamac instalada para compilar: só o CI compila
    for n in ${arquivos//,/ }; do
      baixar "$n" || { echo "ERRO: $n não está publicado. Faça push e espere o CI (Repositório pacman)." >&2; exit 1; }
    done
    echo "==> $nome: baixado do CI (${arquivos//,/ })"
    continue
  fi
  echo "==> $nome: compilando"
  ( cd "$d" && PKGDEST="$REPO" makepkg -f --nodeps --cleanbuild "${SIGN[@]}" )
done

cd "$REPO"
repo-add "${SIGN[@]}" ${GPGKEY:+--key "$GPGKEY"} startraker.db.tar.zst ./*.pkg.tar.zst
echo "Repositório pronto em $REPO ($(grep -c . .reaproveitados | awk '{print $1/2}') arquivos reaproveitados)"
