#!/usr/bin/env python3
"""Startraker: troca textos do CachyOS embutidos nos módulos Python do Calamares.
Roda na sessão live, antes de abrir o instalador. Se o texto original mudar numa
versão nova do cachyos-calamares, avisa e segue (não quebra a instalação)."""
import re, sys
osr = dict(l.strip().split("=", 1) for l in open("/usr/lib/os-release") if "=" in l)
NAME = osr.get("PRETTY_NAME", "StartrakerOS").strip('"')
M = "/usr/lib/calamares/modules"
PALETA = "04121a;ff3b4f;7ee0a1;ffd479;5fa8ff;ff7ab8;9fe3ff;e8f4ff"
patches = {
    f"{M}/bootloader/main.py": [
        (r'"/\+CachyOS\\n"', f'"/+{NAME}\\\\n"'),
        (r'# CachyOS Limine theme', '# Startraker Limine theme'),
        (r'\n[ \t]*config_file\.write\("# Author: diegons490[^\n]*', ''),
        (r'term_palette: [0-9a-f;]+', f'term_palette: {PALETA}'),
        (r'term_palette_bright: [0-9a-f;]+', f'term_palette_bright: {PALETA}'),
        (r'term_foreground: [0-9a-f]+', 'term_foreground: e8f4ff'),
        (r'term_foreground_bright: [0-9a-f]+', 'term_foreground_bright: ffffff'),
        (r'"interface_branding:\\n"', f'"interface_branding: {NAME}\\\\ninterface_branding_colour: 1\\\\n"'),
    ],
    # kernels do StartrakerOS: Zen padrão + LTS de reserva (o CachyOS instalaria linux-cachyos e linux-cachyos-lts)
    f"{M}/pacstrap/main.py": [
        (r'\["linux-cachyos", "linux-cachyos-headers",\s*"linux-cachyos-lts", "linux-cachyos-lts-headers"\]',
         '["linux-zen", "linux-zen-headers", "linux-lts", "linux-lts-headers"]'),
    ],
    f"{M}/chwd/main.py": [
        (r'for CachyOS\.\.\.', 'for StartrakerOS...'),
    ],
}
falhas = 0
for path, subs in patches.items():
    try:
        s = open(path).read()
    except FileNotFoundError:
        print(f"aviso: {path} não existe", file=sys.stderr); continue
    for a, b in subs:
        s, n = re.subn(a, b, s)
        if not n:
            falhas += 1; print(f"aviso: padrão não encontrado em {path}: {a}", file=sys.stderr)
    open(path, "w").write(s)
print(f"módulos ajustados para {NAME} ({falhas} avisos)")
