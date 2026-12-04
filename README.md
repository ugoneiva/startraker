<p align="center"><img src="packages/startraker-branding/startraker-logo.svg" width="128" alt="Startraker"></p>

# Startraker Linux

Distribuição baseada em **Arch Linux** com **GNOME**, repositórios otimizados do **CachyOS** e
**kernel Zen** como padrão. Pronta para jogos e para quem vive no terminal.

> Estado: **pré-alfa**. Geração 1, codinome **Achernar** ([codinomes](docs/codinomes.md)).

## O que vem nela

| Camada | Escolha |
|---|---|
| Base | Arch + repositórios CachyOS (x86-64-v3 quando a CPU suporta) |
| Kernel | `linux-zen` padrão, `linux-lts` de reserva |
| Vídeo | Detecção automática (`startraker-hwdetect`): NVIDIA aberto (Turing+) ou legado 580xx, AMD e Intel via Mesa, híbridos com `nvidia-prime` |
| Disco | btrfs + snapper + snapshots no menu do Limine |
| Desktop | GNOME 51 escuro, acento vermelho, dock embaixo, fonte Inter |
| Jogos | Steam, Lutris, Heroic, Faugus, Wine CachyOS, Proton CachyOS, umu, MangoHud, GameMode, gamescope, ProtonPlus |
| Desempenho | `cachyos-settings` (zram, sysctl, ntsync, ananicy), escalonadores sched-ext |

## Pacotes

Toda a personalização vive em pacotes, então uma máquina instalada recebe as melhorias pelo `pacman -Syu`.

| Pacote | Função |
|---|---|
| `startraker-base` | Kernel, firmware, btrfs/snapper, áudio, rede, repositórios CachyOS |
| `startraker-gnome` | GNOME enxuto + aplicativos + extensões |
| `startraker-settings` | Padrões do GNOME via dconf de sistema |
| `startraker-branding` | Logo, wallpaper, identidade (`os-release`) |
| `startraker-hwdetect` | Detecção de CPU/GPU e escolha de drivers |
| `startraker-gaming` | Perfil gamer completo |

## Compilar

```sh
scripts/build-repo.sh          # compila os pacotes e monta repo/x86_64
python3 tools/gerar-branding.py  # regenera logo e wallpaper
```

## Licença

Código: GPL-3.0-or-later. Arte (logo e wallpapers): CC-BY-SA-4.0.
