#!/usr/bin/env bash
# Startraker: tarefas do primeiro boot (roda uma vez, com internet).
set -u
DONE=/var/lib/startraker/firstboot.done
ok=1

# Loja: liga AUR e Flatpak no Pamac
/usr/lib/startraker/pamac-config

# Flathub + Gear Lever (AppImage integrado ao menu)
if command -v flatpak >/dev/null; then
  flatpak remote-add --system --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo || ok=0
  flatpak install --system -y --noninteractive flathub it.mijorus.gearlever || ok=0
fi

# só marca como feito se deu certo; senão tenta no próximo boot
if (( ok )); then mkdir -p "${DONE%/*}" && touch "$DONE"; fi
