"""Perfil full ASCII de voldwyce (assets/ascii/*): todo hecho con caracteres, en morado."""
import base64
import io
import math
import random
import re
from pathlib import Path

import pyfiglet
from fontTools import subset
from fontTools.ttLib import TTFont

OUT = Path("/home/claude/voldwyce/assets/ascii")
MONO = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")   # licencia Bitstream Vera/DejaVu, libre
LH = 1.188   # alto exacto de los caracteres de bloque y caja: líneas sin huecos
W = 1200
BG = "#0a0612"
C1, C2, C3, C4 = "#3b2a5e", "#6b4f9e", "#a371f7", "#e9dcff"   # de oscuro a brillante
TXT = "#c9a6ff"

ABOUT = [
    ("user", "voldwyce"),
    ("role", "Software Engineer"),
    ("study", "Digital Interaction & Multimedia @ UOC"),
    ("focus", "full-stack · AI-assisted engineering · automation"),
    ("location", "Spain"),
]
STACK = [
    ("languages", "PHP · Java · C# · Lua · TypeScript · JavaScript · Python"),
    ("web", "React · Astro · Tailwind · HTML"),
    ("data", "Node.js · MySQL · SQLite · Bash"),
    ("tools", "Cloudflare · Docker · Git · Linux · VS Code · Blender"),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def face(text):
    f = TTFont(MONO)
    o = subset.Options()
    o.flavor = "woff2"
    o.layout_features = []
    s = subset.Subsetter(o)
    s.populate(text="".join(sorted(set(text) | {" "})))
    s.subset(f)
    b = io.BytesIO()
    f.flavor = "woff2"
    f.save(b)
    return f"@font-face{{font-family:'M';src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format('woff2');}}"


def write(name, w, h, body, css=""):
    txt = "".join(re.sub(r"<[^>]+>", "", m) for m in re.findall(r"<text[^>]*>(.*?)</text>", body, re.S))
    txt = txt.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<style>{face(txt)}text{{font-family:"M",monospace;white-space:pre;font-variant-ligatures:none}}'
           f'.blink{{animation:bl 1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}{css}</style>'
           f'<rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>')
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"ascii/{name}  {len(svg) / 1024:.1f} KB")


# ------------------------------------------------------------------ donut.c
def donut_frames(n=40, cols=44, rows=22):
    ramp = ".,-~:;=!*#$@"
    frames = []
    for f in range(n):
        A = f / n * 2 * math.pi
        B = f / n * 2 * math.pi * 0.5 + 0.4     # B da media vuelta: el bucle cierra igual
        b = [" "] * (cols * rows)
        z = [0.0] * (cols * rows)
        cA, sA, cB, sB = math.cos(A), math.sin(A), math.cos(B), math.sin(B)
        j = 0.0
        while j < 6.28:
            cj, sj = math.cos(j), math.sin(j)
            i = 0.0
            while i < 6.28:
                ci, si = math.cos(i), math.sin(i)
                h = cj + 2
                D = 1 / (si * h * sA + sj * cA + 5)
                t = si * h * cA - sj * sA
                x = int(cols / 2 + cols * 0.45 * D * (ci * h * cB - t * sB))
                y = int(rows / 2 + rows * 0.62 * D * (ci * h * sB + t * cB))
                o = x + cols * y
                N = int(8 * ((sj * sA - si * cj * cA) * cB - si * cj * sA - sj * cA - ci * cj * sB))
                if 0 <= y < rows and 0 <= x < cols and D > z[o]:
                    z[o] = D
                    b[o] = ramp[max(N, 0)]
                i += 0.02
            j += 0.07
        frames.append(["".join(b[r * cols:(r + 1) * cols]) for r in range(rows)])
    return frames


def layer(lines, keep):
    """Deja solo los caracteres de 'keep' (el resto, espacios) para colorear por brillo."""
    return ["".join(c if c in keep else " " for c in ln) for ln in lines]


# ------------------------------------------------------------------ banner
def banner():
    h = 420
    title = pyfiglet.figlet_format("VOLDWYCE", font="ansi_shadow", width=200).rstrip("\n").split("\n")
    title = [l for l in title if l.strip()]
    fs = 19
    cw = fs * 0.602
    tx, ty = 46, 74
    body = []
    # ruido de fondo: puntos y signos tenues que parpadean
    random.seed(3)
    noise = []
    for _ in range(70):
        x, y = random.randint(0, 130), random.randint(0, 27)
        ch = random.choice(".·:+")
        noise.append(f'<text x="{6 + x * 9:.0f}" y="{16 + y * 15}" font-size="13" fill="{C1}" '
                     f'style="animation:tw {random.uniform(2, 5):.1f}s {random.uniform(0, 3):.1f}s infinite">{ch}</text>')
    body.append("".join(noise))
    # título con barrido de brillo
    body.append(f'<defs><linearGradient id="sw" gradientUnits="userSpaceOnUse" x1="0" x2="{W}" y1="0" y2="0">'
                f'<stop offset="0" stop-color="{C3}"/><stop offset=".4" stop-color="{C3}">'
                f'<animate attributeName="offset" values="-.3;1" dur="5s" repeatCount="indefinite"/></stop>'
                f'<stop offset=".5" stop-color="{C4}"><animate attributeName="offset" values="-.2;1.1" dur="5s" repeatCount="indefinite"/></stop>'
                f'<stop offset=".6" stop-color="{C3}"><animate attributeName="offset" values="-.1;1.2" dur="5s" repeatCount="indefinite"/></stop>'
                f'<stop offset="1" stop-color="{C3}"/></linearGradient></defs>')
    for k, ln in enumerate(title):
        body.append(f'<text x="{tx}" y="{ty + k * fs * 1.14:.1f}" font-size="{fs}" letter-spacing="-0.45" fill="url(#sw)">{esc(ln)}</text>')
    yy = ty + len(title) * fs * 1.14 + 34
    body.append(f'<text x="{tx}" y="{yy:.0f}" font-size="19" fill="{TXT}">software engineer <tspan fill="{C3}">·</tspan> full-stack <tspan fill="{C3}">·</tspan> ai tooling</text>')
    body.append(f'<text x="{tx}" y="{yy + 34:.0f}" font-size="17" fill="{C2}"><tspan fill="{C3}">$</tspan> whoami <tspan fill="{C4}">voldwyce</tspan><tspan class="blink" fill="{C4}"> █</tspan></text>')
    # marco ASCII
    ncol = int((W - 24) / 9)
    top = "┌" + "─" * (ncol - 2) + "┐"
    body.append(f'<text x="12" y="20" font-size="15" fill="{C1}">{top}</text>')
    body.append(f'<text x="12" y="{h - 10}" font-size="15" fill="{C1}">{"└" + "─" * (ncol - 2) + "┘"}</text>')
    for y in [20 + i * 15 * LH for i in range(1, int((h - 30) / (15 * LH)))]:
        body.append(f'<text x="12" y="{y:.1f}" font-size="15" fill="{C1}">│</text><text x="{12 + (ncol - 1) * 9}" y="{y:.1f}" font-size="15" fill="{C1}">│</text>')
    body.append(f'<text x="34" y="20" font-size="15" fill="{C2}"> voldwyce@github:~ </text>')
    body.append(f'<text x="{W - 210}" y="{h - 10}" font-size="15" fill="{C2}"> ascii mode </text>')
    # donut
    frames = donut_frames()
    n = len(frames)
    dfs, dx, dy = 13.5, 770, 50
    groups = [(".,-~", C2), (":;=!", C3), ("*#$@", C4)]
    for fi, fr in enumerate(frames):
        g = [f'<g class="fr" style="animation-delay:-{(n - fi) * 0.08:.2f}s">']
        for keep, col in groups:
            lyr = layer(fr, keep)
            for r, ln in enumerate(lyr):
                if ln.strip():
                    g.append(f'<text x="{dx}" y="{dy + r * dfs * 1.15:.1f}" font-size="{dfs}" fill="{col}">{esc(ln)}</text>')
        g.append("</g>")
        body.append("".join(g))
    pct = 100 / n
    css = (f".fr{{opacity:0;animation:fr {n * 0.08:.2f}s steps(1) infinite}}"
           f"@keyframes fr{{0%{{opacity:1}}{pct:.3f}%{{opacity:0}}100%{{opacity:0}}}}"
           f"@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:.9}}}}")
    write("banner.svg", W, h, "".join(body), css)


# ------------------------------------------------------------------ ventanas de texto
def box(name, title, rows_txt, extra_css=""):
    fs = 18
    lh = 28
    ncol = int((W - 24) / (fs * 0.602))
    h = 70 + len(rows_txt) * lh + 30
    b = []
    head = "┌─[ " + title + " ]" + "─" * (ncol - len(title) - 7) + "┐"
    b.append(f'<text x="12" y="30" font-size="{fs}" fill="{C2}">{esc(head)}</text>')
    for y in [30 + i * fs * LH for i in range(1, int((h - 44) / (fs * LH)) + 1)]:
        b.append(f'<text x="12" y="{y:.1f}" font-size="{fs}" fill="{C2}">│</text><text x="{12 + (ncol - 1) * fs * 0.602:.1f}" y="{y:.1f}" font-size="{fs}" fill="{C2}">│</text>')
    b.append(f'<text x="12" y="{h - 14}" font-size="{fs}" fill="{C2}">{"└" + "─" * (ncol - 2) + "┘"}</text>')
    for k, (html, delay) in enumerate(rows_txt):
        b.append(f'<text class="ty" style="animation-delay:{delay:.2f}s" x="44" y="{30 + (k + 1.4) * lh:.0f}" font-size="{fs}" fill="{TXT}">{html}</text>')
    css = ".ty{opacity:0;animation:ty .01s forwards}@keyframes ty{to{opacity:1}}" + extra_css
    write(name, W, h, "".join(b), css)


def about():
    rows = [(f'<tspan fill="{C3}">$</tspan> cat about.txt', 0.1), ("", 0.2)]
    t = 0.4
    for k, v in ABOUT:
        rows.append((f'<tspan fill="{C2}">{k:<10}</tspan><tspan fill="{C3}">-&gt;</tspan>  <tspan fill="{C4}">{esc(v)}</tspan>', t))
        t += 0.25
    rows.append(("", t))
    rows.append((f'<tspan fill="{C3}">$</tspan> <tspan class="blink" fill="{C4}">█</tspan>', t + 0.2))
    box("about.svg", "about", rows)


def stack():
    rows = [(f'<tspan fill="{C3}">$</tspan> ls ~/stack --tree', 0.1), ("", 0.2), (f'<tspan fill="{C2}">stack/</tspan>', 0.3)]
    t = 0.5
    for i, (k, v) in enumerate(STACK):
        br = "└──" if i == len(STACK) - 1 else "├──"
        rows.append((f'<tspan fill="{C2}">{br} </tspan><tspan fill="{C3}">{k:<11}</tspan><tspan fill="{C4}">{esc(v)}</tspan>', t))
        t += 0.25
    rows.append(("", t))
    n = sum(len(v.split(" · ")) for _, v in STACK)
    rows.append((f'<tspan fill="{C2}">4 directories, {n} tools</tspan>', t + 0.15))
    box("stack.svg", "stack", rows)


def bar(name, label):
    h = 50
    fs = 18
    ncol = int(W / (fs * 0.602))
    s = "══[ " + label + " ]" + "═" * (ncol - len(label) - 6)
    body = f'<text x="0" y="32" font-size="{fs}" fill="{C3}">{esc(s)}</text>'
    write(name, W, h, body)


def footer():
    h = 130
    fs = 16
    cw = fs * 0.602
    ncol = int(W / cw) + 40
    # onda ASCII que se desplaza: dos copias para un bucle sin costuras
    ramp = " .:-=+*#"
    rows = 5
    period = 40
    lines = []
    for r in range(rows):
        ln = ""
        for c in range(ncol + period):
            v = math.sin(c / period * 2 * math.pi) * 2 + 2
            ln += "~" if abs(v - r) < 0.6 else ("·" if abs(v - r) < 1.1 else " ")
        lines.append(ln)
    g = "".join(f'<text x="0" y="{20 + r * fs:.0f}" font-size="{fs}" fill="{[C2, C3, C4, C3, C2][r]}">{ln}</text>' for r, ln in enumerate(lines))
    body = (f'<g class="wave">{g}</g>'
            f'<text x="{W / 2}" y="{h - 18}" font-size="17" fill="{C2}" text-anchor="middle">'
            f'<tspan fill="{C3}">$</tspan> exit  <tspan fill="{C1}">//</tspan>  session closed · thanks for stopping by</text>')
    css = f".wave{{animation:wv 4s linear infinite}}@keyframes wv{{from{{transform:translateX(0)}}to{{transform:translateX(-{period * cw:.1f}px)}}}}"
    write("footer.svg", W, h, body, css)


banner()
about()
stack()
for n, l in [("bar-stats", "stats"), ("bar-contrib", "contributions")]:
    bar(n + ".svg", l)
footer()
