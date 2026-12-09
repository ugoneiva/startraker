#!/usr/bin/env python3
"""Gera os temas astronômicos do Startraker em packages/startraker-temas/.

Cada tema tem:
  - fundo escuro (céu noturno)            -> fundos/<id>-escuro.jpg (3840x2160)
  - fundo claro ("carta celeste", papel)  -> fundos/<id>-claro.jpg
  - miniatura para o app Temas            -> miniaturas/<id>.jpg
  - cor de destaque do GNOME (accent-color)
Também gera temas.json (lido pelo app) e startraker-temas.xml (Configurações do GNOME).
Precisa de rsvg-convert e magick (ImageMagick).
"""
import json, math, random, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "packages/startraker-temas"
W, H = 3840, 2160
DEST = "/usr/share/backgrounds/startraker/temas"

# paletas por modo
ESCURO = dict(bg1="#0a2633", bg2="#04121a", tinta="#9fe3ff", estrela="#ffffff", alvo=1.0)
CLARO = dict(bg1="#f4f1ea", bg2="#dfe6ea", tinta="#1d3a4a", estrela="#0d2430", alvo=.85)


def ceu(m, rng, n=900, cx=.5, cy=.5, cores=None):
    """Fundo com gradiente + campo de estrelas."""
    c1, c2 = cores or (m["bg1"], m["bg2"])
    k = W / 640
    est = []
    for _ in range(n if m is ESCURO else n // 2):
        r = (rng.random() * 1.3 + .3) * k * .45
        op = (.25 + rng.random() * .7) * (1 if m is ESCURO else .55)
        est.append(f'<circle cx="{rng.random()*W:.0f}" cy="{rng.random()*H:.0f}" r="{r:.2f}" '
                   f'fill="{m["estrela"] if m is CLARO else (m["tinta"] if rng.random()<.6 else "#ffffff")}" opacity="{op:.2f}"/>')
    grade = ""
    if m is CLARO:  # linhas de coordenadas de carta celeste
        g = []
        for i in range(1, 12):
            g.append(f'<path d="M{W*i/12:.0f} 0V{H}" />')
        for i in range(1, 7):
            g.append(f'<path d="M0 {H*i/7:.0f}H{W}" />')
        grade = f'<g stroke="{m["tinta"]}" stroke-width="2" opacity=".07">{"".join(g)}</g>'
    return (f'<defs><radialGradient id="ceu" cx="{cx}" cy="{cy}" r=".8"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></radialGradient>'
            f'<filter id="b1" filterUnits="userSpaceOnUse" x="{-W*.2:.0f}" y="{-H*.2:.0f}" width="{W*1.4:.0f}" height="{H*1.4:.0f}"><feGaussianBlur stdDeviation="40"/></filter>'
            f'<filter id="b2" filterUnits="userSpaceOnUse" x="{-W*.2:.0f}" y="{-H*.2:.0f}" width="{W*1.4:.0f}" height="{H*1.4:.0f}"><feGaussianBlur stdDeviation="120"/></filter>'
            f'<filter id="b3" filterUnits="userSpaceOnUse" x="{-W*.2:.0f}" y="{-H*.2:.0f}" width="{W*1.4:.0f}" height="{H*1.4:.0f}"><feGaussianBlur stdDeviation="10"/></filter></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#ceu)"/>{grade}{"".join(est)}')


def constelacao(m, pts, linhas, cx, cy, escala, tam, acento, destaque=(), rotulo=None):
    P = [(cx + x * H * escala, cy + y * H * escala) for x, y in pts]
    k = W / 640
    d = "".join(f"M{P[a][0]:.0f} {P[a][1]:.0f}L{P[b][0]:.0f} {P[b][1]:.0f}" for a, b in linhas)
    s = f'<path d="{d}" fill="none" stroke="{m["tinta"]}" stroke-width="{k*.5:.1f}" opacity=".55"/>'
    for i, ((x, y), r) in enumerate(zip(P, tam)):
        cor = acento if i in destaque else (m["estrela"] if m is CLARO else "#ffffff")
        if m is ESCURO:
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r*k*1.6:.0f}" fill="{cor}" opacity=".18" filter="url(#b3)"/>'
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r*k*.5:.1f}" fill="{cor}"/>'
    if rotulo:
        s += (f'<text x="{cx:.0f}" y="{cy + H*escala*.4:.0f}" text-anchor="middle" font-family="Orbitron" '
              f'font-size="{H*.018:.0f}" letter-spacing="{H*.008:.0f}" fill="{m["tinta"]}" opacity=".45">{rotulo}</text>')
    return s


def mira(m, cx, cy, r1, r2, cor):
    k = W / 640
    return (f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r1:.0f}" fill="none" stroke="{cor}" stroke-width="{k*.8:.1f}"/>'
            f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r2:.0f}" fill="none" stroke="{cor}" stroke-width="{k*.5:.1f}" '
            f'stroke-dasharray="{k:.0f} {k*8:.0f}" opacity=".8"/>'
            f'<path d="M{cx:.0f} {cy-r2-H*.03:.0f}v{H*.1:.0f}M{cx:.0f} {cy+r2+H*.03:.0f}v-{H*.1:.0f}'
            f'M{cx-r2-H*.03:.0f} {cy:.0f}h{H*.1:.0f}M{cx+r2+H*.03:.0f} {cy:.0f}h-{H*.1:.0f}" '
            f'stroke="{cor}" stroke-width="{k:.1f}"/>')


# ---------------------------------------------------------------- temas
def reticula(m, rng, ac):
    cx, cy = W / 2, H * .52
    pts = [(-.11, .2), (0, -.17), (.12, .1), (.21, .02), (-.04, -.32)]
    return (ceu(m, rng, cy=.55) +
            constelacao(m, pts, [(0, 1), (1, 2), (2, 0), (2, 3), (1, 4)], cx, cy, 1, [3, 4.5, 3.5, 2.2, 2.2], ac) +
            mira(m, cx, cy, H * .29, H * .39, ac))


def cruzeiro(m, rng, ac):
    cx, cy = W * .64, H * .48
    # Gacrux, Acrux, Mimosa, Imai (δ), Intrometida (ε) + Alfa/Beta Centauro (as "guardas")
    pts = [(0, -.27), (.02, .25), (-.17, -.03), (.15, -.06), (.08, .1), (-.62, .32), (-.48, .2)]
    s = ceu(m, rng, cx=.64, cy=.48)
    # Saco de Carvão (nebulosa escura ao lado da cruz)
    s += (f'<ellipse cx="{cx-H*.19:.0f}" cy="{cy+H*.2:.0f}" rx="{H*.12:.0f}" ry="{H*.09:.0f}" '
          f'fill="{"#020a0f" if m is ESCURO else "#c9d3d8"}" opacity=".8" filter="url(#b1)"/>')
    s += constelacao(m, pts, [(0, 1), (2, 3), (5, 6)], cx, cy, 1, [4, 5.5, 4.5, 3.5, 2.2, 5, 4.2], ac,
                     destaque=(0,), rotulo="CRUZEIRO DO SUL")
    return s


def orion(m, rng, ac):
    cx, cy = W * .36, H * .5
    pts = [(-.15, -.27), (.12, -.24), (-.045, .01), (0, -.01), (.045, -.03), (-.1, .28), (.14, .25), (-.01, -.38)]
    s = ceu(m, rng, cx=.36)
    # Nebulosa de Órion (M42) abaixo do cinturão
    nx, ny = cx + H * .01, cy + H * .13
    s += (f'<ellipse cx="{nx:.0f}" cy="{ny:.0f}" rx="{H*.07:.0f}" ry="{H*.05:.0f}" fill="#ff7ab8" opacity=".35" filter="url(#b1)"/>'
          f'<ellipse cx="{nx:.0f}" cy="{ny:.0f}" rx="{H*.035:.0f}" ry="{H*.03:.0f}" fill="{ac}" opacity=".45" filter="url(#b3)"/>')
    s += constelacao(m, pts, [(0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (0, 7), (1, 7)], cx, cy, 1,
                     [5.5, 4, 3.5, 3.5, 3.5, 3.5, 5.5, 2.5], ac, destaque=(6,), rotulo="ÓRION")
    s += (f'<circle cx="{cx-.15*H:.0f}" cy="{cy-.27*H:.0f}" r="{W/640*2.7:.0f}" fill="#ff9a3c"/>')  # Betelgeuse
    return s


def nebulosa(m, rng, ac):
    s = ceu(m, rng, n=700, cx=.6, cy=.45)
    cores = ["#b07cff", "#ff7ab8", "#5fa8ff", "#7a5cff", "#ff9ad5"]
    op = .45 if m is ESCURO else .28
    for i in range(14):
        x = W * (.35 + rng.random() * .5); y = H * (.2 + rng.random() * .55)
        s += (f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{H*(.12+rng.random()*.2):.0f}" ry="{H*(.06+rng.random()*.12):.0f}" '
              f'transform="rotate({rng.random()*60-30:.0f} {x:.0f} {y:.0f})" fill="{rng.choice(cores)}" '
              f'opacity="{op*(.5+rng.random()*.5):.2f}" filter="url(#b2)"/>')
    for i in range(18):
        x = W * (.4 + rng.random() * .45); y = H * (.25 + rng.random() * .45)
        s += (f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{H*(.05+rng.random()*.1):.0f}" ry="{H*(.015+rng.random()*.03):.0f}" '
              f'transform="rotate({rng.random()*180:.0f} {x:.0f} {y:.0f})" fill="{rng.choice(cores)}" '
              f'opacity="{op*.7:.2f}" filter="url(#b1)"/>')
    # aglomerado jovem no centro
    k = W / 640
    for _ in range(40):
        x = W * .62 + rng.gauss(0, H * .06); y = H * .45 + rng.gauss(0, H * .05)
        r = rng.random() * 1.6 + .5
        cor = "#ffffff" if m is ESCURO else m["estrela"]
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r*k*.5:.1f}" fill="{cor}" opacity="{.6+rng.random()*.4:.2f}"/>'
    return s


def eclipse(m, rng, ac):
    cx, cy, r = W * .5, H * .47, H * .17
    s = ceu(m, rng, n=500)
    raios = ""
    for i in range(36):
        a = i / 36 * 2 * math.pi + rng.random() * .1
        L = r * (1.3 + rng.random() * 1.1)
        raios += (f'<path d="M{cx+math.cos(a)*r:.0f} {cy+math.sin(a)*r:.0f}L{cx+math.cos(a)*L:.0f} {cy+math.sin(a)*L:.0f}" '
                  f'stroke="{ac}" stroke-width="{H*.012:.0f}" stroke-linecap="round" opacity=".5"/>')
    disco = "#02080c" if m is ESCURO else "#1d3a4a"
    s += (f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r*1.35:.0f}" fill="{ac}" opacity=".55" filter="url(#b2)"/>'
          f'<g filter="url(#b1)">{raios}</g>'
          f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r*1.04:.0f}" fill="#fff4dc" opacity=".9" filter="url(#b3)"/>'
          f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{disco}"/>'
          # "anel de diamante"
          f'<circle cx="{cx+r*.72:.0f}" cy="{cy-r*.72:.0f}" r="{H*.03:.0f}" fill="#ffffff" opacity=".9" filter="url(#b1)"/>'
          f'<circle cx="{cx+r*.72:.0f}" cy="{cy-r*.72:.0f}" r="{H*.008:.0f}" fill="#ffffff"/>')
    return s


def aurora(m, rng, ac):
    s = ceu(m, rng, n=700, cy=.2)
    op = .55 if m is ESCURO else .35
    for i, cor in enumerate([ac, "#7ee0a1", "#5fd0ff", ac]):
        y0 = H * (.32 + i * .06)
        pts = " ".join(f"{x:.0f},{y0 + math.sin(x / W * 6.3 + i) * H * .07 + math.sin(x / W * 17 + i * 2) * H * .02:.0f}"
                       for x in range(-200, W + 400, 160))
        s += (f'<polyline points="{pts}" fill="none" stroke="{cor}" stroke-width="{H*.09:.0f}" '
              f'opacity="{op*(.9-i*.15):.2f}" filter="url(#b2)"/>'
              f'<polyline points="{pts}" fill="none" stroke="{cor}" stroke-width="{H*.012:.0f}" '
              f'opacity="{op*.6:.2f}" filter="url(#b1)"/>')
    # horizonte: montanhas
    morro = "M0 {h}".format(h=H)
    x = 0
    while x <= W:
        morro += f" L{x:.0f} {H*(.8 + .07*math.sin(x/W*5.1) + .04*math.sin(x/W*13.7) + .015*rng.random()):.0f}"
        x += 80
    morro += f" L{W} {H} Z"
    s += f'<path d="{morro}" fill="{"#020a0f" if m is ESCURO else "#2a4553"}"/>'
    return s


def aneis(m, rng, ac):
    cx, cy, r = W * .62, H * .5, H * .2
    s = ceu(m, rng, cx=.62)
    claro = m is CLARO
    s += (f'<defs><radialGradient id="pl" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#f3e2b8"/>'
          f'<stop offset=".6" stop-color="#c79c5e"/><stop offset="1" stop-color="{"#3a2a14" if not claro else "#8a6a3e"}"/></radialGradient>'
          f'<clipPath id="tras"><rect x="0" y="0" width="{W}" height="{cy:.0f}"/></clipPath></defs>')
    def anel(clip):
        g = ""
        for i, (f, w_, o) in enumerate([(1.55, .05, .55), (1.8, .09, .7), (2.08, .04, .45), (2.25, .015, .6)]):
            g += (f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{r*f:.0f}" ry="{r*f*.28:.0f}" fill="none" '
                  f'stroke="{ac if i == 1 else "#e8d9b0"}" stroke-width="{r*w_:.0f}" opacity="{o}"/>')
        return f'<g transform="rotate(-14 {cx:.0f} {cy:.0f})"{clip}>{g}</g>'
    s += anel(' clip-path="url(#tras)"')
    s += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="url(#pl)"/>'
    s += (f'<g transform="rotate(-14 {cx:.0f} {cy:.0f})"><path d="M{cx-r:.0f} {cy-r*.15:.0f} Q{cx:.0f} {cy+r*.1:.0f} {cx+r:.0f} {cy-r*.15:.0f}" '
          f'stroke="#8a6a3e" stroke-width="{r*.06:.0f}" fill="none" opacity=".35"/></g>')
    # metade da frente do anel (por cima do planeta)
    s += anel(' clip-path="url(#frente)"')
    s = s.replace('</clipPath></defs>', f'</clipPath><clipPath id="frente"><rect x="0" y="{cy:.0f}" width="{W}" height="{H}"/></clipPath></defs>', 1)
    # lua
    s += f'<circle cx="{W*.25:.0f}" cy="{H*.3:.0f}" r="{H*.018:.0f}" fill="#d9e4ea"/>'
    return s


def vialactea(m, rng, ac):
    s = ceu(m, rng, n=600)
    # faixa diagonal: brilho difuso + estrelas densas + faixa escura de poeira
    ang = -24
    cx, cy = W / 2, H / 2
    brilho = "#cfe6ff" if m is ESCURO else "#8aa4b8"
    s += (f'<g transform="rotate({ang} {cx} {cy})">'
          f'<ellipse cx="{cx}" cy="{cy}" rx="{W*.75:.0f}" ry="{H*.16:.0f}" fill="{brilho}" opacity=".22" filter="url(#b2)"/>'
          f'<ellipse cx="{cx+W*.08:.0f}" cy="{cy}" rx="{W*.3:.0f}" ry="{H*.08:.0f}" fill="#ffd9a8" opacity=".18" filter="url(#b2)"/>')
    k = W / 640
    est = ""
    for _ in range(2600):
        x = rng.uniform(-W * .3, W * 1.3); y = cy + rng.gauss(0, H * .09)
        cor = "#ffffff" if m is ESCURO else m["estrela"]
        est += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{(rng.random()*.9+.2)*k*.4:.2f}" fill="{cor}" opacity="{.2+rng.random()*.6:.2f}"/>'
    s += est
    poeira = "#03101a" if m is ESCURO else "#dfe6ea"
    s += (f'<path d="M{-W*.3:.0f} {cy+H*.01:.0f} C{W*.2:.0f} {cy-H*.05:.0f} {W*.5:.0f} {cy+H*.06:.0f} {W*1.3:.0f} {cy-H*.01:.0f}" '
          f'stroke="{poeira}" stroke-width="{H*.035:.0f}" fill="none" opacity=".75" filter="url(#b1)"/></g>')
    s += mira(m, W * .78, H * .3, H * .05, H * .07, ac)
    return s


TEMAS = [
    # id, nome, descrição, accent do GNOME, cor do destaque (escuro, claro), função
    ("reticula", "Retícula", "A mira sobre Achernar: o tema original do StartrakerOS.", "red", ("#ff3b4f", "#c8102e"), reticula),
    ("cruzeiro", "Cruzeiro do Sul", "A constelação do céu do Brasil, com as estrelas-guarda e o Saco de Carvão.", "yellow", ("#ffd479", "#b8860b"), cruzeiro),
    ("orion", "Órion", "O caçador, com Betelgeuse, Rigel e a nebulosa abaixo do cinturão.", "blue", ("#5fa8ff", "#1f5fbf"), orion),
    ("nebulosa", "Nebulosa", "Berçário de estrelas em violeta e rosa.", "purple", ("#b07cff", "#6b3fc2"), nebulosa),
    ("eclipse", "Eclipse", "A coroa solar no instante da totalidade.", "orange", ("#ff9a3c", "#d0661a"), eclipse),
    ("aurora", "Aurora", "Cortinas de luz sobre as montanhas.", "green", ("#4fe3a0", "#1f9a63"), aurora),
    ("aneis", "Anéis", "Um gigante gasoso e seus anéis.", "teal", ("#3fd0c9", "#16867f"), aneis),
    ("vialactea", "Via Láctea", "A faixa da galáxia atravessando o céu.", "slate", ("#8fa3b8", "#4e6377"), vialactea),
]


def render(svg_body, out, w=W, h=H, q=90):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{svg_body}</svg>'
    with tempfile.TemporaryDirectory() as d:
        sv, pn = Path(d) / "t.svg", Path(d) / "t.png"
        sv.write_text(svg)
        subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), "-o", pn, sv], check=True)
        subprocess.run(["magick", pn, "-strip", "-interlace", "Plane", "-sampling-factor", "4:4:4",
                        "-quality", str(q), out], check=True)


def main():
    (OUT / "fundos").mkdir(parents=True, exist_ok=True)
    (OUT / "miniaturas").mkdir(exist_ok=True)
    manifesto, xml = [], []
    for i, (tid, nome, desc, accent, (ac_e, ac_c), fn) in enumerate(TEMAS):
        for modo, m, ac in (("escuro", ESCURO, ac_e), ("claro", CLARO, ac_c)):
            body = fn(m, random.Random(1000 + i), ac)
            render(body, OUT / f"fundos/{tid}-{modo}.jpg")
            if modo == "escuro":
                render(body, OUT / f"miniaturas/{tid}.jpg", 480, 270, 88)
            else:
                render(body, OUT / f"miniaturas/{tid}-claro.jpg", 480, 270, 88)
        manifesto.append(dict(id=tid, nome=nome, descricao=desc, accent=accent,
                              claro=f"{DEST}/{tid}-claro.jpg", escuro=f"{DEST}/{tid}-escuro.jpg"))
        xml.append(f'''  <wallpaper deleted="false">
    <name>Startraker — {nome}</name>
    <filename>{DEST}/{tid}-claro.jpg</filename>
    <filename-dark>{DEST}/{tid}-escuro.jpg</filename-dark>
    <options>zoom</options>
    <shade_type>solid</shade_type>
    <pcolor>#04121a</pcolor>
    <scolor>#04121a</scolor>
  </wallpaper>''')
        print("ok", tid)
    (OUT / "temas.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n")
    (OUT / "startraker-temas.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">\n<wallpapers>\n'
        + "\n".join(xml) + "\n</wallpapers>\n")


if __name__ == "__main__":
    main()
