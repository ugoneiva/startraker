#!/usr/bin/env bash
# Gera a ISO do Startraker. Rode como root:  sudo scripts/build-iso.sh
# Antes, como usuário normal:                scripts/build-repo.sh
# Variáveis: WORKDIR (padrão /var/tmp/startraker-iso), OUTDIR (padrão <projeto>/out)
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORKDIR=${WORKDIR:-/var/tmp/startraker-iso}
OUTDIR=${OUTDIR:-$ROOT/out}
REPO=$ROOT/repo/x86_64

[[ $EUID -eq 0 ]] || { echo "Rode com sudo: sudo $0" >&2; exit 1; }
[[ -f $REPO/startraker.db ]] || { echo "Repositório local ausente. Rode antes (sem sudo): scripts/build-repo.sh" >&2; exit 1; }
command -v mkarchiso >/dev/null || { echo "Instale o archiso: pacman -S archiso" >&2; exit 1; }
[[ -d /usr/lib/grub/x86_64-efi ]] || { echo "O menu UEFI da ISO usa GRUB. Instale (não altera o seu boot): pacman -S grub" >&2; exit 1; }

mkdir -p "$OUTDIR"
LOG="$OUTDIR/build-$(date +%Y%m%d-%H%M).log"
exec > >(tee -a "$LOG") 2>&1
[[ -n ${SUDO_USER:-} ]] && chown "$SUDO_USER": "$OUTDIR" "$LOG"
echo "==> Log em $LOG"
echo "==> Limpando $WORKDIR"
rm -rf "$WORKDIR"
mkdir -p "$WORKDIR" "$OUTDIR"
cp -a "$ROOT/iso" "$WORKDIR/profile"
sed -i "s|@STARTRAKER_REPO@|file://$REPO|" "$WORKDIR/profile/pacman.conf"

echo "==> Gerando a ISO (isso leva de 10 a 30 minutos)"
# O mkarchiso usa o cache de pacotes da máquina. Os pacotes do Startraker são recompilados com o mesmo
# número de versão, então uma cópia de um build anterior no cache teria o mesmo nome e outra soma
# (o pacman acusaria "corrupted"). Remove do cache só as cópias dos pacotes do repo/x86_64 local.
CACHE=$(pacman-conf CacheDir 2>/dev/null | head -1); CACHE=${CACHE:-/var/cache/pacman/pkg/}
for f in "$REPO"/*.pkg.tar.zst; do rm -f "$CACHE/$(basename "$f")" "$CACHE/$(basename "$f").sig"; done
echo "==> Cache: removidas cópias antigas dos pacotes do Startraker em $CACHE"
mkarchiso -v -r -w "$WORKDIR/work" -o "$OUTDIR" "$WORKDIR/profile"

if [[ -n ${SUDO_USER:-} ]]; then chown -R "$SUDO_USER": "$OUTDIR"; fi
rm -rf "$WORKDIR"
ls -lh "$OUTDIR"/*.iso
