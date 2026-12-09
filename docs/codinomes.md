# Codinomes do StartrakerOS

O StartrakerOS é *rolling release* (atualiza continuamente, como o Arch). Os codinomes marcam
**gerações**: cada nova versão maior do GNOME (duas por ano, março e setembro) inaugura um
codinome, e as ISOs mensais daquela geração levam o mesmo nome.

Os nomes são estrelas brilhantes, em ordem alfabética, para saber de cara qual é mais nova.

| Geração | Codinome | Estrela | GNOME |
|---|---|---|---|
| 1 | **Achernar** | α Eridani, a ponta do rio Erídano | 51 |
| 2 | Betelgeuse | α Orionis, a supergigante vermelha | 52 |
| 3 | Canopus | α Carinae, a 2ª mais brilhante do céu | 53 |
| 4 | Deneb | α Cygni, a cauda do Cisne | 54 |
| 5 | Elnath | β Tauri, o chifre do Touro | 55 |
| 6 | Fomalhaut | α Piscis Austrini | 56 |
| 7 | Gacrux | γ Crucis, o topo do Cruzeiro do Sul | 57 |
| 8 | Hadar | β Centauri | 58 |
| 9 | Izar | ε Boötis | 59 |
| 10 | Kochab | β Ursae Minoris | 60 |
| 11 | Mira | ο Ceti, a "maravilhosa" | 61 |
| 12 | Nunki | σ Sagittarii | 62 |
| 13 | Polaris | α Ursae Minoris, a estrela-guia | 63 |
| 14 | Rigel | β Orionis | 64 |
| 15 | Sirius | α Canis Majoris, a mais brilhante | 65 |
| 16 | Vega | α Lyrae | 66 |

Nome da ISO: `startraker-<codinome>-AAAA.MM-x86_64.iso`, ex.: `startraker-achernar-2026.12-x86_64.iso`.

## Trocar de geração (checklist)

1. `CODINOME` na raiz do projeto → novo nome; rode `python3 tools/gerar-branding.py`
   (regenera Plymouth, GDM, splash da ISO e telas do instalador).
2. `packages/startraker-branding/PKGBUILD` → `_codename=` e suba o `pkgver`
   (gera `os-release` e `lsb-release`; o menu do Limine e os snapshots herdam daqui).
3. `packages/startraker-calamares-config/calamares/branding/startraker/branding.desc` → `version`.
4. `iso/profiledef.sh` (`iso_version`) e títulos em `iso/syslinux`, `iso/efiboot`, `iso/grub`.
5. Esta tabela: a nova geração passa a ser a atual.
