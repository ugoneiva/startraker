#!/usr/bin/env bash
# Assina a ISO mais recente de out/ (rode como usuário normal, não com sudo).
# Gera: <iso>.sig (assinatura GPG) e <iso>.sha256 (soma de verificação).
# O GNOME vai pedir a senha da chave Startraker.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
FPR=${GPGKEY:-A6A1EB484E16DE347FC52CE79C2DD0537680C133}
ISO=$(ls -t "$ROOT"/out/*.iso 2>/dev/null | head -1) || true
[[ -n ${ISO:-} ]] || { echo "Nenhuma ISO em out/. Gere com: sudo scripts/build-iso.sh" >&2; exit 1; }
[[ $EUID -ne 0 ]] || { echo "Rode sem sudo (a chave está no seu chaveiro pessoal)." >&2; exit 1; }

cd "$(dirname "$ISO")"
f=$(basename "$ISO")
echo "==> Soma SHA-256"
sha256sum "$f" > "$f.sha256"
echo "==> Assinatura GPG (chave $FPR)"
gpg --yes --detach-sign -u "$FPR" -o "$f.sig" "$f"
gpg --verify "$f.sig" "$f"
ls -lh "$f" "$f.sig" "$f.sha256"
