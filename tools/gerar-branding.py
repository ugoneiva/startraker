#!/usr/bin/env python3
"""Gera logo e wallpaper do Startraker (SVG) em packages/startraker-branding/."""
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "packages/startraker-branding"
OUT.mkdir(parents=True, exist_ok=True)
GELO, RET, VACUO = "#9fe3ff", "#ff3b4f", "#04121a"

LOGO = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="256" height="256">
<circle cx="50" cy="50" r="46" fill="{VACUO}" stroke="{GELO}" stroke-width="3"/>
<circle cx="50" cy="50" r="24" fill="none" stroke="{RET}" stroke-width="2.5"/>
<path d="M50 18v12M50 70v12M18 50h12M70 50h12" stroke="{RET}" stroke-width="2.5"/>
<path d="M40 58 L50 40 L62 54Z" fill="none" stroke="{GELO}" stroke-width="1.5"/>
<circle cx="40" cy="58" r="3" fill="#fff"/><circle cx="50" cy="40" r="4" fill="#fff"/><circle cx="62" cy="54" r="2.5" fill="#fff"/>
</svg>
'''

def wallpaper(W=3840, H=2160):
    s = 7
    def rnd():
        nonlocal s
        s = s * 16807 % 2147483647
        return s / 2147483647
    k = W / 640
    stars = "".join(
        f'<circle cx="{rnd()*W:.0f}" cy="{rnd()*H:.0f}" r="{(rnd()*1.3+.3)*k*.45:.2f}" fill="{GELO}" opacity="{.25+rnd()*.7:.2f}"/>'
        for _ in range(900))
    cx, cy = W/2, H*.52
    pts = [(-.11, .2), (0, -.17), (.12, .1), (.21, .02), (-.04, -.32)]
    P = [(cx + x*H, cy + y*H) for x, y in pts]
    tri = f'M{P[0][0]:.0f} {P[0][1]:.0f} L{P[1][0]:.0f} {P[1][1]:.0f} L{P[2][0]:.0f} {P[2][1]:.0f} Z M{P[2][0]:.0f} {P[2][1]:.0f} L{P[3][0]:.0f} {P[3][1]:.0f} M{P[1][0]:.0f} {P[1][1]:.0f} L{P[4][0]:.0f} {P[4][1]:.0f}'
    big = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r*k*.5:.1f}" fill="#fff"/>'
                  for (x, y), r in zip(P, [3, 4.5, 3.5, 2.2, 2.2]))
    r1, r2 = H*.29, H*.39
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs><radialGradient id="g" cx=".5" cy=".55" r=".75"><stop offset="0" stop-color="#0a2633"/><stop offset="1" stop-color="{VACUO}"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="url(#g)"/>{stars}
<path d="{tri}" fill="none" stroke="{GELO}" stroke-width="{k*.5:.1f}" opacity=".5"/>{big}
<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r1:.0f}" fill="none" stroke="{RET}" stroke-width="{k*.8:.1f}"/>
<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r2:.0f}" fill="none" stroke="{RET}" stroke-width="{k*.5:.1f}" stroke-dasharray="{k*1:.0f} {k*8:.0f}" opacity=".8"/>
<path d="M{cx:.0f} {cy-r2-H*.03:.0f}v{H*.1:.0f}M{cx:.0f} {cy+r2+H*.03:.0f}v-{H*.1:.0f}M{cx-r2-H*.03:.0f} {cy:.0f}h{H*.1:.0f}M{cx+r2+H*.03:.0f} {cy:.0f}h-{H*.1:.0f}" stroke="{RET}" stroke-width="{k*1:.1f}"/>
</svg>
'''

(OUT / "startraker-logo.svg").write_text(LOGO)
(OUT / "startraker-reticula.svg").write_text(wallpaper())
print("ok:", *sorted(p.name for p in OUT.iterdir()))

# ---------------------------------------------------------------------------
# PNGs derivados — precisa do rsvg-convert (librsvg) e da fonte Orbitron
# (tools/fonts/Orbitron.ttf, OFL; instale em ~/.local/share/fonts antes de rodar)
import shutil, subprocess, tempfile
ROOT = OUT.parent.parent
CODENAME = (ROOT / "CODINOME").read_text().strip()
B = OUT.parent / "startraker-calamares-config/calamares/branding/startraker"
PLY = OUT
LOGO_INNER = LOGO.split("\n", 1)[1].rsplit("</svg>", 1)[0]

def wordmark(w, h, vertical, bg=None, sub=True):
    bgr = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    if vertical:
        L = h * .5; x = (w - L) / 2
        txt = (f'<text x="{w/2}" y="{L + h*.2}" text-anchor="middle" font-family="Orbitron" font-weight="800" '
               f'font-size="{h*.13:.0f}" letter-spacing="{h*.012:.1f}" fill="#ffffff">STARTRAKER<tspan fill="{GELO}">OS</tspan></text>')
        if sub:
            txt += (f'<text x="{w/2}" y="{L + h*.33}" text-anchor="middle" font-family="Orbitron" font-weight="500" '
                    f'font-size="{h*.075:.0f}" letter-spacing="{h*.02:.1f}" fill="{RET}">{CODENAME.upper()}</text>')
        g = f'<g transform="translate({x} 0) scale({L/100})">{LOGO_INNER}</g>'
    else:
        L = h; tx = L + h * .25
        txt = (f'<text x="{tx}" y="{h*.58}" font-family="Orbitron" font-weight="800" font-size="{h*.42:.0f}" '
               f'letter-spacing="{h*.03:.1f}" fill="#ffffff">STARTRAKER<tspan fill="{GELO}">OS</tspan></text>')
        if sub:
            txt += (f'<text x="{tx+2}" y="{h*.9}" font-family="Orbitron" font-weight="500" font-size="{h*.2:.0f}" '
                    f'letter-spacing="{h*.06:.1f}" fill="{RET}">{CODENAME.upper()}</text>')
        g = f'<g transform="scale({L/100})">{LOGO_INNER}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{bgr}{g}{txt}</svg>'

def png(svg_text, out, *args):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as t:
        t.write(svg_text)
    subprocess.run(["rsvg-convert", *args, t.name, "-o", str(out)], check=True)

if shutil.which("rsvg-convert"):
    wall = (OUT / "startraker-reticula.svg").read_text()
    logo = (OUT / "startraker-logo.svg").read_text()
    png(wall, OUT / "limine-splash.png", "-w", "1920", "-h", "1080")
    png(logo, B / "logo.png", "-w", "256")
    png(logo, B / "icon.png", "-w", "128")
    png(wordmark(560, 360, True), B / "welcome.png")
    png(wordmark(640, 96, False), OUT / "gdm-logo.png")              # tela de login (GDM)
    png(wordmark(420, 300, True), PLY / "plymouth-watermark.png")              # boot (Plymouth)
    # splash do menu BIOS da ISO (syslinux, 640x480): céu + marca no topo, menu abaixo
    import random
    rnd = random.Random(7)
    st = "".join(f'<circle cx="{rnd.random()*640:.0f}" cy="{rnd.random()*480:.0f}" r="{rnd.random()*.9+.3:.1f}" '
                 f'fill="{GELO}" opacity="{.25+rnd.random()*.6:.2f}"/>' for _ in range(160))
    wm = wordmark(240, 150, True).split(">", 1)[1].rsplit("</svg>", 1)[0]
    splash = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 480" width="640" height="480">'
              f'<defs><radialGradient id="g" cx=".5" cy=".2" r=".9"><stop offset="0" stop-color="#0a2633"/>'
              f'<stop offset="1" stop-color="{VACUO}"/></radialGradient></defs>'
              f'<rect width="640" height="480" fill="url(#g)"/>{st}<g transform="translate(200 18)">{wm}</g></svg>')
    png(splash, ROOT / "iso/syslinux/splash.png", "-w", "640", "-h", "480")
    # fundo do menu UEFI da ISO (GRUB, 1920x1080): mesmo céu, marca maior no topo
    st2 = "".join(f'<circle cx="{rnd.random()*1920:.0f}" cy="{rnd.random()*1080:.0f}" r="{rnd.random()*1.4+.4:.1f}" '
                  f'fill="{GELO}" opacity="{.25+rnd.random()*.6:.2f}"/>' for _ in range(420))
    wm2 = wordmark(480, 300, True).split(">", 1)[1].rsplit("</svg>", 1)[0]
    grubbg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">'
              f'<defs><radialGradient id="g" cx=".5" cy=".25" r=".9"><stop offset="0" stop-color="#0a2633"/>'
              f'<stop offset="1" stop-color="{VACUO}"/></radialGradient></defs>'
              f'<rect width="1920" height="1080" fill="url(#g)"/>{st2}<g transform="translate(720 60)">{wm2}</g></svg>')
    png(grubbg, ROOT / "iso/grub/themes/startraker/fundo.png", "-w", "1920", "-h", "1080")
    print("PNGs regenerados para o codinome", CODENAME)

# logo em texto para o fastfetch ($1 = vermelho da retícula, $2 = gelo)
(OUT / "fastfetch-logo.txt").write_text(r"""$1           |
$1      .----+----.
$1    .'     |     '.
$1   /   $2*$1   |       \
$1  |     $2\$1  |   $2*$1    |
$1--+------$2\$1-+--$2/$1-----+--
$1  |       $2*$1+$2-'$1      |
$1   \       |       /
$1    '.     |     .'
$1      '----+----'
$1           |
""")
