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

# PNGs derivados (splash do Limine e imagens do instalador) — precisa do rsvg-convert (librsvg)
import shutil, subprocess
if shutil.which("rsvg-convert"):
    B = OUT.parent / "startraker-calamares-config/calamares/branding/startraker"
    for svg, args, png in [
        ("startraker-reticula.svg", ["-w", "1920", "-h", "1080"], OUT / "limine-splash.png"),
        ("startraker-logo.svg", ["-w", "256"], B / "logo.png"),
        ("startraker-logo.svg", ["-w", "128"], B / "icon.png"),
        ("startraker-logo.svg", ["-w", "320"], B / "welcome.png"),
    ]:
        subprocess.run(["rsvg-convert", *args, str(OUT / svg), "-o", str(png)], check=True)
    print("PNGs regenerados")
