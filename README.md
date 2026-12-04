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
| `startraker-base` | Kernel, firmware, btrfs/snapper + Btrfs Assistant, áudio, rede, fish/starship/btop/eza/bat/zoxide, aviso de reinício necessário |
| `startraker-gnome` | GNOME enxuto + aplicativos + extensões + VLC |
| `startraker-central` | **Startraker Central**: boas-vindas, aplicativos opcionais (pacman, AUR, Flatpak), disco de jogos, ajustes; sincroniza o driver NVIDIA dos apps Flatpak |
| `startraker-escritorio` | LibreOffice em português, dicionário pt-BR e fontes compatíveis com o Office |
| `startraker-dicionario-pt-br` | Dicionário VERO e hifenização pt-BR (LibreOffice, Firefox, hunspell) |
| `startraker-seguranca` | Perfil Segurança/SOC: VPNs corporativas, nmap, Wireshark, Remmina, ufw, token A3 |
| `fortivpn-client` / `strongswan-ikev1` | Cliente VPN IPsec para FortiGate e strongSwan com IKEv1 (opcional) |
| `startraker-acer-predator` | Turbo, perfis, ventoinhas e RGB do Acer Predator PT316-51s (instalado só nesse modelo) |
| `startraker-settings` | Padrões do GNOME via dconf de sistema |
| `startraker-temas` | 8 temas astronômicos (fundo claro/escuro + cor de destaque) e o app **Temas Startraker** |
| `startraker-branding` | Logo, wallpaper, identidade (`os-release`) |
| `startraker-hwdetect` | Detecção de CPU/GPU/modelo: drivers, PRIME/switcheroo, nvidia-powerd e extras de hardware |
| `startraker-gaming` | Perfil gamer completo |
| `startraker-calamares-config` | Instalador: perfis, Limine, marca e apresentação |
| `startraker-keyring` | Chave GPG que assina os pacotes (o `pacman` exige assinatura) |

## Compilar

```sh
scripts/build-repo.sh             # compila os pacotes e monta repo/x86_64 (usuário normal)
sudo scripts/build-iso.sh         # gera out/startraker-achernar-AAAA.MM-x86_64.iso
scripts/sign-iso.sh               # assina a ISO (.sig) e gera o .sha256
scripts/test-iso.sh               # testa a ISO numa VM QEMU (UEFI)
python3 tools/gerar-branding.py   # regenera logo, wallpaper e imagens do instalador
```

O repositório pacman público é publicado pelo GitHub Actions (contêiner Arch limpo) na
release [`repo`](https://github.com/ugoneiva/startraker/releases/tag/repo).

## Instalador

Calamares do CachyOS com configuração própria (`startraker-calamares-config`): instalação online,
btrfs + Limine, drivers pelo `chwd` e perfis opcionais (Gamer, Loja, Impressão, Redes e segurança,
Desenvolvimento, Virtualização). A loja é o Pamac (repositórios, AUR e Flatpak) + Gear Lever para AppImage.

## Verificar downloads

Veja [docs/verificar-iso.md](docs/verificar-iso.md). Impressão digital da chave do projeto:
`A6A1 EB48 4E16 DE34 7FC5  2CE7 9C2D D053 7680 C133`

## Licença

Código: GPL-3.0-or-later. Arte (logo e wallpapers): CC-BY-SA-4.0.
