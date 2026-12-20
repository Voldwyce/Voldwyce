"""Banner retro de voldwyce: monitor de fósforo morado.
Título trazado con fuente vectorial (Hershey), electrocardiograma que barre la pantalla
y una figura de Lissajous girando."""
import base64
import io
import math
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from HersheyFonts import HersheyFonts

VT = Path("/home/claude/fontdl/fontsource-vt323-5.3.1/package/files/vt323-latin-400-normal.woff2")
OUT = Path("/home/claude/voldwyce/assets/retro/banner.svg")

W, H = 1200, 420
BG = "#0a0612"
GLOW = "#e9dcff"
TXT = "#b893ff"
DIM = "#5d4690"
ACC = "#a371f7"
GRID = "#2a1d48"

# pantalla interior
SX, SY, SW, SH = 22, 22, W - 44, H - 44


def face(text):
    f = TTFont(VT)
    o = subset.Options()
    o.flavor = "woff2"
    s = subset.Subsetter(o)
    s.populate(text="".join(sorted(set(text) | {" "})))
    s.subset(f)
    b = io.BytesIO()
    f.flavor = "woff2"
    f.save(b)
    return f"@font-face{{font-family:'VT';src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format('woff2');}}"


# ---------------------------------------------------------------- título vectorial
hf = HersheyFonts()
hf.load_default_font("futuram")      # trazo doble, más grueso que futural
hf.normalize_rendering(100)          # altura de mayúscula ~100
segs = list(hf.lines_for_text("VOLDWYCE"))
xs = [p[0] for s in segs for p in s]
ys = [p[1] for s in segs for p in s]
tw = max(xs) - min(xs)
TX, TY = 70, 168                      # base del título
scale = 600 / tw


def tp(p):
    return TX + (p[0] - min(xs)) * scale, TY - (p[1] - min(ys)) * scale


# unir segmentos contiguos en trazos para que la animación de dibujo sea fluida
strokes = []
for a, b in segs:
    a, b = tp(a), tp(b)
    if strokes and math.dist(strokes[-1][-1], a) < 0.01:
        strokes[-1].append(b)
    else:
        strokes.append([a, b])
title_paths = []
t = 0.0
for st in strokes:
    L = sum(math.dist(st[i], st[i + 1]) for i in range(len(st) - 1))
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in st)
    dur = max(0.06, L / 900)
    title_paths.append(
        f'<path d="{d}" stroke-dasharray="{L:.1f}" stroke-dashoffset="{L:.1f}" '
        f'style="animation:draw {dur:.2f}s linear {t:.2f}s forwards"/>'
    )
    t += dur * 0.55
TITLE_END = t

# ---------------------------------------------------------------- electrocardiograma
BASE = 330
PERIOD = 260                          # px por latido


def ecg_y(u):
    """Forma de un latido en u ∈ [0,1)."""
    g = lambda c, w, a: a * math.exp(-((u - c) / w) ** 2)
    return -(g(0.18, 0.035, 10) - g(0.33, 0.012, 9) + g(0.36, 0.012, 62) - g(0.39, 0.014, 20) + g(0.62, 0.06, 16))


pts = []
x = SX + 10
while x <= SX + SW - 10:
    u = ((x - SX) % PERIOD) / PERIOD
    pts.append((x, BASE + ecg_y(u)))
    x += 2
ecg_d = "M" + "L".join(f"{x:.0f} {y:.1f}" for x, y in pts)
ECG_DUR = 4.2
ecg_len = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))

# ---------------------------------------------------------------- Lissajous
LX, LY, LR = 1000, 150, 92
FR = 60
liss_frames = []
for f in range(FR + 1):
    ph = f / FR * 2 * math.pi
    p = [(LX + LR * math.sin(3 * s + ph), LY + LR * 0.82 * math.sin(2 * s))
         for s in [i / 160 * 2 * math.pi for i in range(161)]]
    liss_frames.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p))

# ---------------------------------------------------------------- retícula
grid = []
for i in range(1, 12):
    x = SX + SW * i / 12
    grid.append(f'<line x1="{x:.1f}" y1="{SY}" x2="{x:.1f}" y2="{SY + SH}"/>')
for j in range(1, 8):
    y = SY + SH * j / 8
    grid.append(f'<line x1="{SX}" y1="{y:.1f}" x2="{SX + SW}" y2="{y:.1f}"/>')
ticks = []
cy = SY + SH / 2
for i in range(0, 61):
    x = SX + SW * i / 60
    ticks.append(f'<line x1="{x:.1f}" y1="{cy - 4}" x2="{x:.1f}" y2="{cy + 4}"/>')

SUB = "SOFTWARE ENGINEER · FULL-STACK · AI TOOLING"
LABELS = ["CH1  VOLDWYCE.SYS", "TRIG ● LOCKED", "200ms/DIV", "72 BPM", "X-Y MODE", "SIGNAL OK"]

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="VOLDWYCE, software engineer.">
<title>VOLDWYCE</title>
<defs>
<style>{face(SUB + "".join(LABELS) + "> _")}
.vt{{font-family:'VT',monospace}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.ecg{{stroke-dasharray:{ecg_len:.0f} {ecg_len:.0f};animation:sweep {ECG_DUR}s linear infinite}}
@keyframes sweep{{from{{stroke-dashoffset:{ecg_len:.0f}}}to{{stroke-dashoffset:0}}}}
.fade{{animation:fade {ECG_DUR}s linear infinite}}
@keyframes fade{{0%{{opacity:.0}}10%{{opacity:.35}}100%{{opacity:.35}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.beat{{animation:beat {PERIOD / ((SW - 20) / ECG_DUR):.3f}s ease-out infinite}}
@keyframes beat{{0%{{opacity:1}}40%{{opacity:.3}}100%{{opacity:1}}}}
.fl{{animation:fl 5s infinite}}
@keyframes fl{{0%,100%{{opacity:1}}61%{{opacity:1}}62%{{opacity:.85}}63%{{opacity:1}}}}
.sub{{opacity:0;animation:in .4s steps(4) {TITLE_END + 0.2:.2f}s forwards}}
@keyframes in{{to{{opacity:1}}}}
.roll{{animation:roll 7s linear infinite}}
@keyframes roll{{from{{transform:translateY(-90px)}}to{{transform:translateY({H + 20}px)}}}}
</style>
<radialGradient id="scr" cx="45%" cy="40%" r="80%"><stop offset="0" stop-color="#1c1033"/><stop offset=".6" stop-color="#110a20"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<pattern id="sl" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity=".35"/></pattern>
<radialGradient id="vg" cx="50%" cy="50%" r="70%"><stop offset=".62" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient>
<filter id="beam" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="1" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="screen"><rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="26"/></clipPath>
</defs>

<rect width="{W}" height="{H}" rx="30" fill="#151021"/>
<rect x="6" y="6" width="{W - 12}" height="{H - 12}" rx="26" fill="none" stroke="#231a36" stroke-width="2"/>
<g clip-path="url(#screen)">
<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" fill="url(#scr)"/>
<g stroke="{GRID}" stroke-width="1">{"".join(grid)}</g>
<g stroke="{GRID}" stroke-width="1" opacity=".9">{"".join(ticks)}</g>

<g class="fl">
<!-- Lissajous -->
<path d="{liss_frames[0]}" fill="none" stroke="{ACC}" stroke-width="1.6" stroke-opacity=".85" filter="url(#beam)">
  <animate attributeName="d" dur="9s" repeatCount="indefinite" values="{";".join(liss_frames)}"/>
</path>

<!-- título vectorial -->
<g fill="none" stroke="{GLOW}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" filter="url(#beam)">{"".join(title_paths)}</g>

<!-- textos -->
<text class="vt sub" x="{TX}" y="{TY + 44}" font-size="30" fill="{TXT}" letter-spacing="2" filter="url(#soft)">{SUB.replace("·", f'<tspan fill="{ACC}">·</tspan>')}</text>
<text class="vt sub" x="{TX}" y="{TY + 80}" font-size="26" fill="{DIM}"><tspan fill="{ACC}">&gt;</tspan> {LABELS[5]}<tspan class="blink" fill="{GLOW}"> _</tspan></text>
<text class="vt" x="{SX + 22}" y="{SY + 30}" font-size="22" fill="{DIM}">{LABELS[0]}</text>
<text class="vt" x="{SX + SW - 22}" y="{SY + 30}" font-size="22" fill="{DIM}" text-anchor="end">{LABELS[1].replace("●", f'<tspan fill="{ACC}" class="blink">●</tspan>')}</text>
<text class="vt" x="{LX}" y="{LY + LR + 34}" font-size="22" fill="{DIM}" text-anchor="middle">{LABELS[4]}</text>
<text class="vt" x="{SX + 22}" y="{SY + SH - 16}" font-size="22" fill="{DIM}">{LABELS[2]}</text>
<text class="vt" x="{SX + SW - 22}" y="{SY + SH - 16}" font-size="24" fill="{TXT}" text-anchor="end"><tspan class="beat" fill="{ACC}">♥</tspan> {LABELS[3]}</text>

<!-- electrocardiograma: rastro tenue + barrido brillante -->
<path class="fade" d="{ecg_d}" fill="none" stroke="{ACC}" stroke-width="2" stroke-linejoin="round"/>
<path class="ecg" d="{ecg_d}" fill="none" stroke="{GLOW}" stroke-width="2.6" stroke-linejoin="round" filter="url(#beam)"/>
</g>

<rect class="roll" x="{SX}" y="0" width="{SW}" height="70" fill="{ACC}" opacity=".05"/>
<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" fill="url(#sl)"/>
<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" fill="url(#vg)"/>
</g>
</svg>'''
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(svg, encoding="utf-8")
print(f"{OUT.stat().st_size / 1024:.1f} KB, título dibujado en {TITLE_END:.1f}s, {len(strokes)} trazos")
