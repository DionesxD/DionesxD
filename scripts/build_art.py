"""Draws banner.svg, terminal.svg and prometeus.svg.

Text becomes outlines, so it looks the same on every machine.
Needs: pip install fonttools, and the Cascadia Mono font (ships with Windows 11).
Run:   python scripts/build_art.py
"""
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONT = "C:/Windows/Fonts/CascadiaMono.ttf"
OUT = Path(__file__).resolve().parent.parent / "assets"

BG, PANEL, LINE = "#060B16", "#0B1424", "#1C2C47"
TEXT, MUTED = "#E6EEFB", "#8CA0BF"
BLUE, CYAN, FIRE = "#3B82FF", "#38D9F5", "#FFB454"

FONTS = {w: instantiateVariableFont(TTFont(FONT), {"wght": w}) for w in (400, 700)}
SETS = {w: (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm) for w, f in FONTS.items()}


def width(s, size, w=400):
    glyphs, cmap, upm = SETS[w]
    return sum(glyphs[cmap[ord(c)]].width for c in s) * size / upm


def outline(s, x, y, size, w=400):
    glyphs, cmap, upm = SETS[w]
    k, parts = size / upm, []
    for c in s:
        g = glyphs[cmap[ord(c)]]
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        parts.append(pen.getCommands())
        x += g.width * k
    return parts


def text(s, x, y, size, fill=TEXT, w=400, anchor="start", extra=""):
    if anchor == "middle":
        x -= width(s, size, w) / 2
    return f'<path fill="{fill}" {extra} d="{"".join(outline(s, x, y, size, w))}"/>'


def svg(name, w, h, title, css, body):
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{title}</title><style>{css}</style>{body}</svg>\n",
        encoding="utf-8",
    )


def banner():
    W, H = 1280, 360
    b = [f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
         f'<pattern id="g" width="32" height="32" patternUnits="userSpaceOnUse"><circle cx="16" cy="16" r="1" fill="{LINE}"/></pattern></defs>'
         f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#g)"/>']
    trace = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'

    # The bus leaves the page on the left, feeds the flask, and exits on the right.
    bus = ["M-10 300H820L846 326H1290", "M-10 316H806L832 342H1290"]
    for d in bus:
        b.append(f'<path {trace} stroke="{LINE}" stroke-width="3" d="{d}"/>')
    b.append(f'<path {trace} class="p" stroke="{CYAN}" stroke-width="3" pathLength="100" d="{bus[0]}"/>')
    b.append(f'<path {trace} class="p q" stroke="{BLUE}" stroke-width="3" pathLength="100" d="{bus[1]}"/>')

    # Liquid made of circuit traces: each one climbs from the bus and ends in a via.
    b.append(f'<path fill="#0D2140" d="M1004 196H1116L1160 278Q1170 298 1148 298H972Q950 298 960 278Z"/>')
    runs = [("M1000 326V282L984 266", 984, 266, BLUE), ("M1024 326V262L1012 250V232", 1012, 232, CYAN),
            ("M1048 326V270L1040 262V214", 1040, 214, BLUE), ("M1072 326V250L1064 242V240", 1064, 240, FIRE),
            ("M1096 326V262L1090 256V218", 1090, 218, CYAN), ("M1120 326V284L1134 270", 1134, 270, BLUE)]
    for d, x, y, c in runs:
        b.append(f'<path {trace} stroke="{c}" stroke-width="3" d="{d}"/>'
                 f'<circle cx="{x}" cy="{y}" r="6" fill="{BG}" stroke="{c}" stroke-width="3"/>')
    b.append(f'<circle class="f" cx="1064" cy="240" r="13" fill="none" stroke="{FIRE}" stroke-width="2"/>')
    b.append(f'<path {trace} stroke="{TEXT}" stroke-width="5" d="M1024 52H1096M1034 52V140L960 278Q950 298 972 298H1148Q1170 298 1160 278L1086 140V52"/>')
    for i, (x, r) in enumerate([(1052, 5), (1070, 4), (1060, 6)]):
        b.append(f'<circle class="b" style="animation-delay:{i * 1.7}s" cx="{x}" cy="{[166, 128, 92][i]}" r="{r}" fill="none" stroke="{CYAN}" stroke-width="2.5"/>')

    b.append(text("MR. J'S ", 64, 176, 116, TEXT, 700))
    b.append(text("LAB", 64 + width("MR. J'S ", 116, 700), 176, 116, CYAN, 700))
    b.append(text("A personal engineering lab", 68, 226, 29, TEXT))
    b.append(text("by Johnny Alejandro", 68, 262, 29, MUTED))
    b.append("</g>")
    css = (".p{stroke-dasharray:5 95;animation:p 7s linear infinite}.q{animation-duration:11s}"
           "@keyframes p{from{stroke-dashoffset:5}to{stroke-dashoffset:-95}}"
           ".b{animation:b 5.1s ease-in-out infinite}@keyframes b{0%,100%{transform:translateY(5px)}50%{transform:translateY(-7px)}}"
           ".f{animation:f 3s ease-in-out infinite}@keyframes f{0%,100%{opacity:.15}50%{opacity:.9}}")
    svg("banner.svg", W, H, "Mr. J's Lab, a personal engineering lab by Johnny Alejandro", css, "".join(b))


def terminal(name, title, lines):
    size, lead, x0, W = 21, 33, 32, 840
    prompt, cw = "mrj@lab:~$ ", width("m", 21)
    y, t, b = 92, 0.5, []
    rnd = random.Random(7)
    for cmd, outs in lines:
        b.append(text(prompt, x0, y, size, BLUE, 700, extra=f'class="k" style="animation-delay:{t:.2f}s"'))
        t += 0.35
        for d in outline(cmd, x0 + cw * len(prompt), y, size):
            if d:
                b.append(f'<path class="k" style="animation-delay:{t:.2f}s" fill="{TEXT}" d="{d}"/>')
            t += rnd.uniform(0.05, 0.11)
        t += 0.25
        y += lead
        for o in outs:
            b.append(text(o, x0, y, size, CYAN if o.startswith("prometeus/") else MUTED, extra=f'class="k" style="animation-delay:{t:.2f}s"'))
            t += 0.12
            y += lead
        y += 9
        t += 0.45
    b.append(text(prompt, x0, y, size, BLUE, 700, extra=f'class="k" style="animation-delay:{t:.2f}s"'))
    b.append(f'<g class="k" style="animation-delay:{t:.2f}s"><rect class="c" x="{x0 + cw * len(prompt):.1f}" y="{y - 18}" width="12" height="23" fill="{CYAN}"/></g>')
    H = y + 30
    frame = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
             f'<path stroke="{LINE}" stroke-width="2" d="M1 48H{W - 1}"/>'
             + "".join(f'<circle cx="{30 + i * 24}" cy="25" r="7" fill="none" stroke="{MUTED}" stroke-width="2"/>' for i in range(3))
             + text("mrj@lab", W / 2, 31, 18, MUTED, anchor="middle"))
    css = (".k{animation:k .01s linear both}@keyframes k{from{opacity:0}to{opacity:1}}"
           ".c{animation:c 1.1s steps(1) infinite}@keyframes c{50%{opacity:0}}")
    svg(name, W, H, title, css, frame + "".join(b))


def pantheon(name, title, gods, asks, hub_note):
    W, H, hx, hy = 840, 432, 432, 216
    rows = {g: 48 + i * 48 for i, (g, _) in enumerate(gods)}
    curve = lambda y: f"M{hx + 46} {hy}C{hx + 100} {hy} {hx + 80} {y} {hx + 140} {y}"
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>']
    for g, what in gods:
        y = rows[g]
        b.append(f'<path fill="none" stroke="{LINE}" stroke-width="2.5" d="{curve(y)}"/>'
                 f'<circle cx="{hx + 146}" cy="{y}" r="6" fill="{PANEL}" stroke="{MUTED}" stroke-width="2.5"/>')
        b.append(text(g, hx + 166, y + 7, 21, TEXT, 700) + text(what, hx + 272, y + 7, 19, MUTED))
    b.append(f'<path stroke="{LINE}" stroke-width="2.5" d="M340 {hy}H{hx - 46}"/>')
    b.append(f'<rect x="24" y="{hy - 32}" width="316" height="64" rx="12" fill="{BG}" stroke="{LINE}" stroke-width="2"/>')
    for i, (q, g) in enumerate(asks):
        y = rows[g]
        b.append(f'<g class="a a{i}">' + text(q, 182, hy + 7, 19, TEXT, anchor="middle")
                 + f'<path fill="none" stroke="{FIRE}" stroke-width="3" d="M340 {hy}H{hx - 46}{curve(y)}"/>'
                 f'<circle cx="{hx + 146}" cy="{y}" r="7" fill="{FIRE}"/>' + text(g, hx + 166, y + 7, 21, FIRE, 700) + "</g>")
    flame = "M0 -26C3 -12 17 -7 17 9A17 17 0 0 1 -17 9C-17 0 -11 -4 -9 -11C-5 -7 -3 -6 -2 -3C2 -10 2 -18 0 -26Z"
    b.append(f'<circle cx="{hx}" cy="{hy}" r="46" fill="{BG}" stroke="{FIRE}" stroke-width="3"/>'
             f'<path fill="{FIRE}" transform="translate({hx} {hy})" d="{flame}"/>')
    b.append(text("Prometeus", hx, hy + 78, 21, TEXT, 700, "middle"))
    b += [text(s, hx, hy + 104 + i * 24, 18, MUTED, anchor="middle") for i, s in enumerate(hub_note)]
    css = (".a1,.a2{opacity:0}.a{animation:a 15s linear infinite}.a0{animation-delay:-.6s}.a1{animation-delay:4.4s}.a2{animation-delay:9.4s}"
           "@keyframes a{0%{opacity:0}3%,31%{opacity:1}33.5%,100%{opacity:0}}")
    svg(name, W, H, title, css, "".join(b))


OUT.mkdir(exist_ok=True)
banner()
terminal("terminal.svg", "Terminal introducing Johnny Alejandro: IT, security, infrastructure and AI", [
    ("whoami", ["Johnny Alejandro", "IT, security, infrastructure, AI. Rio de Janeiro."]),
    ("uptime", ["7+ years in IT, 2+ of them teaching it"]),
    ("ls ~/lab", ["prometeus/  security-lab/  ioc/  client-work/"]),
    ("cat motto.txt", ["Build things. Break things. Understand things."]),
])
terminal("terminal.pt-BR.svg", "Terminal que apresenta Johnny Alejandro: TI, segurança, infraestrutura e IA", [
    ("whoami", ["Johnny Alejandro", "TI, segurança, infraestrutura, IA. Rio de Janeiro."]),
    ("uptime", ["7+ anos em TI, mais de 2 deles dando aula"]),
    ("ls ~/lab", ["prometeus/  security-lab/  ioc/  clientes/"]),
    ("cat lema.txt", ["Construir. Quebrar. Entender."]),
])
pantheon("prometeus.svg", "Prometeus receives a question and routes it to one of eight specialist agents", [
    ("Hermes", "traffic"), ("Apolo", "weather"), ("Cronos", "calendar"), ("Athena", "ideas"),
    ("Atlas", "homelab"), ("Higeia", "health"), ("Plutão", "finance"), ("Hefesto", "code"),
], [("Will it rain tomorrow?", "Apolo"), ("Is the server healthy?", "Atlas"), ("Why did this crash?", "Hefesto")], ["picks who", "answers"])
pantheon("prometeus.pt-BR.svg", "O Prometeus recebe uma pergunta e a encaminha a um de oito agentes especialistas", [
    ("Hermes", "trânsito"), ("Apolo", "clima"), ("Cronos", "agenda"), ("Athena", "ideias"),
    ("Atlas", "homelab"), ("Higeia", "saúde"), ("Plutão", "finanças"), ("Hefesto", "código"),
], [("Vai chover amanhã?", "Apolo"), ("O servidor está bem?", "Atlas"), ("Por que isso quebrou?", "Hefesto")], ["escolhe", "quem responde"])
