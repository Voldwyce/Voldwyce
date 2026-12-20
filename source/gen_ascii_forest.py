"""Banner ASCII 'wallpaper' de voldwyce, dibujado carácter a carácter:
bosque de pinos por capas, luna sombreada, montañas, niebla, estrellas y luciérnagas."""
import base64
import io
import math
from pathlib import Path

import numpy as np
import pyfiglet
from fontTools import subset
from fontTools.ttLib import TTFont

OUT = Path("/home/claude/voldwyce/assets/ascii/scene.svg")
MONO = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
COLS, ROWS = 160, 46
FS = 1192 / COLS / 0.602
CW, LH = FS * 0.602, FS * 1.188
W, H = round(COLS * CW), round(ROWS * LH)
rng = np.random.default_rng(12)

PAL = ["#1a1230", "#2a1d48", "#3b2a5e", "#4e3682", "#63459f", "#7d55cc", "#9366e6",
       "#a371f7", "#b893ff", "#c9a6ff", "#dcc6ff", "#eee4ff", "#ffffff"]
G = np.full((ROWS, COLS), " ", dtype="<U1")
C = np.zeros((ROWS, COLS), dtype=int)
Z = np.full((ROWS, COLS), -1.0)         # profundidad pintada (mayor = más cerca)


def put(r, c, ch, col, z=0.0):
    if 0 <= r < ROWS and 0 <= c < COLS and z >= Z[r, c]:
        G[r, c], C[r, c], Z[r, c] = ch, col, z


# ------------------------------------------------------------------ cielo: estrellas
for _ in range(140):
    r, c = rng.integers(0, 26), rng.integers(0, COLS)
    put(r, c, rng.choice(list("..`'·+*")), int(rng.choice([2, 3, 4, 6, 8])), -0.9)

# ------------------------------------------------------------------ luna sombreada
MR, MC, RAD = 11, 118, 8.5
RAMP = " .:-=+*#%@"
for r in range(ROWS):
    for c in range(COLS):
        dx = (c - MC) * (CW / LH)        # corrige que la celda es más alta que ancha
        dy = (r - MR)
        d = math.hypot(dx, dy)
        if d < RAD:
            nz = math.sqrt(max(0, 1 - (d / RAD) ** 2))
            nx, ny = dx / RAD, dy / RAD
            l = max(0.0, -0.45 * nx - 0.55 * ny + 0.7 * nz)
            # manchas (mares) por ruido simple
            mare = 0.18 * (math.sin(c * 0.9 + r * 0.4) + math.sin(c * 0.37 - r * 1.3)) > 0.12
            if mare:
                l *= 0.72
            ch = RAMP[min(9, int(l * 9.99))]
            put(r, c, ch, min(12, 6 + int(l * 6.5)), 0.5)
        elif d < RAD + 6:                  # halo
            t = 1 - (d - RAD) / 6
            if rng.random() < t * 0.55:
                put(r, c, ":" if t > 0.6 else ".", 3 + int(t * 3), -0.5)

# ------------------------------------------------------------------ montañas
def ridge_line(seed, base, amp, scale):
    rr = np.random.default_rng(seed)
    pts = rr.random(int(COLS / scale) + 3)
    out = []
    for c in range(COLS):
        x = c / scale
        i = int(x)
        f = x - i
        f = f * f * (3 - 2 * f)
        out.append(base - amp * (pts[i] * (1 - f) + pts[i + 1] * f))
    return np.array(out)


for seed, base, amp, scale, col, fill, z in [(3, 30, 11, 22, 4, ".", 0.0), (4, 33, 8, 14, 3, ":", 0.1)]:
    h = ridge_line(seed, base, amp, scale)
    for c in range(COLS):
        top = int(round(h[c]))
        prev = int(round(h[c - 1])) if c else top
        nxt = int(round(h[c + 1])) if c < COLS - 1 else top
        ch = "_" if prev == top == nxt else ("/" if nxt < top or prev > top else "\\")
        put(top, c, ch, col + 2, z)
        for r in range(top + 1, ROWS):
            if rng.random() < 0.35:
                put(r, c, fill, col - 1, z - 0.01)

# ------------------------------------------------------------------ niebla
FOG_ROW = 35
for r in range(FOG_ROW - 2, FOG_ROW + 3):
    dens = 1 - abs(r - FOG_ROW) / 3
    for c in range(COLS):
        if rng.random() < 0.35 * dens:
            put(r, c, rng.choice(list("~-~.")), 5 + int(dens * 3), 0.25)


# ------------------------------------------------------------------ pinos
def pine(base_r, c0, height, z, edge_col, fill_col, fill_ch, trunk=True):
    tiers = max(2, height // 4)
    rows_per = height / tiers
    r = base_r - height
    put(r, c0, "^", edge_col + 1, z)
    for t in range(tiers):
        for k in range(int(round(rows_per)) + 1):
            rr = int(r + 1 + t * rows_per * 0.85 + k)
            half = 1 + int((t * 0.9 + k) * 0.95)
            for dc in range(-half, half + 1):
                if dc == -half:
                    put(rr, c0 + dc, "/", edge_col, z)
                elif dc == half:
                    put(rr, c0 + dc, "\\", edge_col, z)
                elif dc == 0 and k == int(round(rows_per)) and t < tiers - 1:
                    put(rr, c0 + dc, "|", fill_col + 1, z)
                else:
                    # borde iluminado por la luna (derecha) un poco más claro
                    lit = fill_col + (1 if dc > half * 0.5 else 0)
                    put(rr, c0 + dc, fill_ch, lit, z)
            # piso inferior de cada nivel con guion bajo
        last = int(r + 1 + t * rows_per * 0.85 + round(rows_per))
        h2 = 1 + int((t * 0.9 + round(rows_per)) * 0.95)
        for dc in range(-h2 + 1, h2):
            if rng.random() < 0.5:
                put(last, c0 + dc, "_", edge_col - 1, z)
    if trunk:
        tb = int(r + 1 + (tiers - 1) * rows_per * 0.85 + rows_per) + 1
        for rr in range(tb, base_r + 1):
            put(rr, c0, "|", fill_col + 2, z)
            put(rr, c0 + 1, "|", fill_col + 1, z)


# fondo: pinos pequeños y apagados
for c in rng.permutation(np.arange(2, COLS - 2, 5))[:30]:
    pine(37, int(c + rng.integers(-2, 3)), int(rng.integers(7, 11)), 0.3, 4, 2, ".", trunk=False)
# medio
for c in rng.permutation(np.arange(4, COLS - 4, 9))[:16]:
    pine(41, int(c + rng.integers(-3, 4)), int(rng.integers(11, 16)), 0.6, 6, 2, ":")
# primer plano: grandes y oscuros, sin tapar el título
for c, hgt in [(6, 30), (150, 32), (104, 20), (132, 24)]:
    pine(ROWS - 1, c, hgt, 0.9, 7, 1, "#")

# suelo
for c in range(COLS):
    put(ROWS - 1, c, rng.choice(list("_.,_'_")), 3, 0.95)

# ------------------------------------------------------------------ título
title = [l for l in pyfiglet.figlet_format("VOLDWYCE", font="ansi_shadow", width=300).split("\n") if l.strip()]
TR, TC = 7, 18
for i, ln in enumerate(title):
    for j, ch in enumerate(ln):
        if ch != " ":
            put(TR + i, TC + j, ch, 12 if ch == "█" else 7, 2.0)
        elif 0 <= TR + i < ROWS and 0 <= TC + j < COLS and Z[TR + i, TC + j] < 0:
            put(TR + i, TC + j, " ", 0, 2.0)          # aclara estrellas detrás del título
SUB = "software engineer · full-stack · ai tooling"
WHO = "$ whoami  voldwyce"
for j, ch in enumerate(SUB):
    put(TR + len(title) + 1, TC + 1 + j, ch, 10, 2.0)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


rows_svg = []
for r in range(ROWS):
    spans, cur, buf = [], int(C[r, 0]), ""
    for c in range(COLS):
        ch = G[r, c]
        col = int(C[r, c]) if ch != " " else cur
        if col != cur and buf:
            spans.append(f'<tspan fill="{PAL[cur]}">{esc(buf)}</tspan>')
            buf = ""
        cur = col
        buf += ch
    spans.append(f'<tspan fill="{PAL[cur]}">{esc(buf)}</tspan>')
    rows_svg.append(f'<text x="0" y="{(r + 0.8) * LH:.2f}">{"".join(spans)}</text>')

# ------------------------------------------------------------------ animación
anim = []
for _ in range(36):
    r, c = int(rng.integers(0, 24)), int(rng.integers(0, COLS))
    if G[r, c] == " ":
        anim.append(f'<text class="tw" style="animation-delay:{rng.uniform(0, 4):.1f}s;animation-duration:{rng.uniform(2, 5):.1f}s" '
                    f'x="{c * CW:.1f}" y="{(r + 0.8) * LH:.1f}" fill="#eee4ff">{rng.choice(list("*+·"))}</text>')
fog = "".join(rng.choice(list("~ ~-  ~ .  ~~ "), size=COLS * 2))
anim.append(f'<g class="fog"><text x="0" y="{(FOG_ROW + 0.8) * LH:.1f}" fill="#c9a6ff" opacity=".35">{esc(fog)}</text>'
            f'<text x="0" y="{(FOG_ROW + 1.8) * LH:.1f}" fill="#b893ff" opacity=".25">{esc(fog[::-1])}</text></g>')
for _ in range(18):
    r, c = int(rng.integers(34, ROWS - 2)), int(rng.integers(0, COLS))
    d = rng.uniform(3, 7)
    anim.append(f'<text class="ff" style="animation-delay:-{rng.uniform(0, d):.1f}s;animation-duration:{d:.1f}s" '
                f'x="{c * CW:.1f}" y="{(r + 0.8) * LH:.1f}" fill="#f6efff">•</text>')
anim.append(f'<text x="{(TC + 1) * CW:.1f}" y="{(TR + len(title) + 2.8) * LH:.1f}" fill="#b893ff">{esc(WHO)}<tspan class="blink" fill="#ffffff"> █</tspan></text>')

txt = "".join(G.flatten()) + SUB + WHO + "*+·~-•█"
f = TTFont(MONO)
o = subset.Options()
o.flavor = "woff2"
o.layout_features = []
sb = subset.Subsetter(o)
sb.populate(text="".join(sorted(set(txt) | {" "})))
sb.subset(f)
b = io.BytesIO()
f.flavor = "woff2"
f.save(b)
font = base64.b64encode(b.getvalue()).decode()

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="ASCII art of a moonlit purple pine forest with the title VOLDWYCE. Software engineer, full-stack, AI tooling.">
<style>@font-face{{font-family:'M';src:url(data:font/woff2;base64,{font}) format('woff2');}}
text{{font-family:'M',monospace;font-size:{FS:.2f}px;white-space:pre;font-variant-ligatures:none}}
.tw{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{0%,100%{{opacity:.1}}50%{{opacity:1}}}}
.ff{{animation:ff 5s ease-in-out infinite}}@keyframes ff{{0%,100%{{opacity:0;transform:translate(0,0)}}40%{{opacity:1}}60%{{opacity:.85;transform:translate(16px,-12px)}}}}
.fog{{animation:fog 45s linear infinite}}@keyframes fog{{from{{transform:translateX(0)}}to{{transform:translateX(-{COLS * CW:.1f}px)}}}}
.blink{{animation:bl 1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="{W}" height="{H}" fill="#07040e"/>
{"".join(rows_svg)}
{"".join(anim)}
</svg>'''
OUT.write_text(svg, encoding="utf-8")
print(W, H, f"{len(svg) / 1024:.0f} KB")
