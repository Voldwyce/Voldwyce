"""Dos pieles para el perfil de voldwyce:
   A) CRT de fósforo morado (assets/retro/*)
   B) escritorio estilo años 90 (assets/win98/*)
"""
import base64
import io
import re
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path("/home/claude/voldwyce/assets")
VT = Path("/home/claude/fontdl/fontsource-vt323-5.3.1/package/files/vt323-latin-400-normal.woff2")
W = 1200

# ------------------------------------------------------------------ contenido compartido
ABOUT = [
    ("USER", "voldwyce"),
    ("ROLE", "Software Engineer"),
    ("STUDY", "Digital Interaction & Multimedia @ UOC"),
    ("FOCUS", "full-stack · AI-assisted engineering · automation"),
    ("LOCATION", "Spain"),
]
STACK = [
    ("LANGUAGES", ["PHP", "JAVA", "CSHARP", "LUA", "TYPESCRIPT", "JAVASCRIPT", "PYTHON"]),
    ("WEB", ["REACT", "ASTRO", "TAILWIND", "HTML"]),
    ("DATA", ["NODEJS", "MYSQL", "SQLITE", "BASH"]),
    ("TOOLS", ["CLOUDFLARE", "DOCKER", "GIT", "LINUX", "VSCODE", "BLENDER"]),
]


def face(name, path, text):
    font = TTFont(path)
    o = subset.Options()
    o.flavor = "woff2"
    s = subset.Subsetter(o)
    s.populate(text="".join(sorted(set(text) | {" "})))
    s.subset(font)
    b = io.BytesIO()
    font.flavor = "woff2"
    font.save(b)
    return f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format('woff2');}}"


def text_of(svg):
    t = "".join(re.sub(r"<[^>]+>", "", m) for m in re.findall(r"<text[^>]*>(.*?)</text>", svg, re.S))
    return t.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write(path, w, h, body, css="", defs="", font=True):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<defs>{defs}</defs><style>@@F@@{css}</style>{body}</svg>')
    svg = svg.replace("@@F@@", face("VT", VT, text_of(svg)) if font else "")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    print(f"{path.relative_to(ROOT)}  {len(svg) / 1024:.1f} KB")


# ================================================================== A) CRT morado
P_BG = "#0a0612"
P_GLOW = "#c9a6ff"
P_TXT = "#b893ff"
P_DIM = "#6b4f9e"
P_ACC = "#a371f7"

CRT_DEFS = f'''
<radialGradient id="screen" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#1a0f2e"/><stop offset="1" stop-color="{P_BG}"/></radialGradient>
<pattern id="sl" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity=".35"/></pattern>
<radialGradient id="vg" cx="50%" cy="50%" r="70%"><stop offset=".65" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".7"/></radialGradient>
<filter id="ph" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="0.9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
'''
CRT_CSS = f'''
.vt{{font-family:'VT',monospace}}
.fl{{animation:fl 4s infinite}}
@keyframes fl{{0%,100%{{opacity:1}}48%{{opacity:1}}50%{{opacity:.86}}52%{{opacity:1}}}}
.ln{{opacity:0;animation:ln .01s forwards}}
@keyframes ln{{to{{opacity:1}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.roll{{animation:roll 6s linear infinite}}
@keyframes roll{{from{{transform:translateY(-80px)}}to{{transform:translateY(700px)}}}}
'''


def crt_frame(w, h, inner):
    return (f'<rect width="{w}" height="{h}" rx="18" fill="#14101c"/>'
            f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="14" fill="url(#screen)"/>'
            f'<g class="fl" filter="url(#ph)">{inner}</g>'
            f'<rect class="roll" x="10" y="0" width="{w - 20}" height="60" fill="{P_ACC}" opacity=".05"/>'
            f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="14" fill="url(#sl)"/>'
            f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="14" fill="url(#vg)"/>')


def crt_about():
    lines = [
        (P_DIM, "VOLDWYCE BIOS v2.6  ·  (C) 2026"),
        (P_DIM, "MEMORY TEST ............................ 640K OK"),
        (P_TXT, "> BOOTING VOLDWYCE.SYS ................. OK"),
        None,
    ]
    for k, v in ABOUT:
        lines.append(("kv", (k, v)))
    lines += [None, (P_ACC, "> STATUS ....... ONLINE")]
    h = 64 + len(lines) * 30 + 40
    out, y, t = [], 60, 0.15
    for ln in lines:
        if ln is None:
            y += 30
            continue
        c, v = ln
        if c == "kv":
            k, val = v
            txt = (f'<tspan fill="{P_ACC}">&gt;</tspan> <tspan fill="{P_TXT}">{k}</tspan>'
                   f'<tspan fill="{P_DIM}"> {"." * (13 - len(k))} </tspan><tspan fill="{P_GLOW}">{esc(val)}</tspan>')
        else:
            txt = esc(v)
        last = ln is lines[-1]
        cur = f'<tspan class="blink" fill="{P_GLOW}">█</tspan>' if last else ""
        out.append(f'<text class="vt ln" style="animation-delay:{t:.2f}s" x="44" y="{y}" font-size="28" fill="{c if c != "kv" else P_TXT}">{txt}{cur}</text>')
        y += 30
        t += 0.28
    write(ROOT / "retro/boot.svg", W, h, crt_frame(W, h, "".join(out)), CRT_CSS, CRT_DEFS)


def crt_stack():
    n_files = sum(len(v) for _, v in STACK)
    rows = [f'<text class="vt" x="44" y="62" font-size="28" fill="{P_TXT}">C:\\VOLDWYCE\\STACK&gt; dir /w</text>']
    y = 110
    for cat, items in STACK:
        rows.append(f'<text class="vt" x="44" y="{y}" font-size="26" fill="{P_DIM}">[{cat}]</text>')
        x = 240
        for it in items:
            ext = ".EXE" if cat in ("LANGUAGES", "TOOLS") else ".SYS"
            rows.append(f'<text class="vt" x="{x}" y="{y}" font-size="26" fill="{P_GLOW}">{it}<tspan fill="{P_DIM}">{ext}</tspan></text>')
            x += len(it + ext) * 13 + 34
            if x > W - 200:
                x = 240
                y += 32
        y += 46
    rows.append(f'<text class="vt" x="44" y="{y}" font-size="26" fill="{P_TXT}">        {n_files} file(s)        ∞ bytes free</text>')
    rows.append(f'<text class="vt" x="44" y="{y + 40}" font-size="28" fill="{P_TXT}">C:\\VOLDWYCE\\STACK&gt; <tspan class="blink" fill="{P_GLOW}">█</tspan></text>')
    h = y + 80
    write(ROOT / "retro/stack.svg", W, h, crt_frame(W, h, "".join(rows)), CRT_CSS, CRT_DEFS)


def crt_bar(name, label):
    h = 56
    tw = len(label) * 13 + 40
    body = (f'<rect width="{W}" height="{h}" fill="#0d1117"/><rect x="0" y="26" width="{W}" height="2" fill="{P_DIM}"/>'
            f'<rect x="0" y="30" width="{W}" height="2" fill="{P_DIM}"/>'
            f'<rect x="40" y="10" width="{tw}" height="38" fill="{P_ACC}"/>'
            f'<text class="vt" x="{40 + tw / 2}" y="38" font-size="30" fill="{P_BG}" text-anchor="middle">{label}</text>'
            f'<text class="vt blink" x="{W - 40}" y="38" font-size="26" fill="{P_ACC}" text-anchor="end">■</text>')
    write(ROOT / f"retro/{name}.svg", W, h, body, CRT_CSS)


def crt_footer():
    h = 110
    body = (f'<rect width="{W}" height="{h}" fill="#0d1117"/><text class="vt" x="{W / 2}" y="52" font-size="34" fill="{P_GLOW}" text-anchor="middle" filter="url(#ph)">'
            f'PRESS ANY KEY TO CONTINUE<tspan class="blink">_</tspan></text>'
            f'<text class="vt" x="{W / 2}" y="88" font-size="22" fill="{P_DIM}" text-anchor="middle">(C) 2026 VOLDWYCE  ·  ALL SYSTEMS NOMINAL</text>')
    write(ROOT / "retro/footer.svg", W, h, body, CRT_CSS, CRT_DEFS)


# ================================================================== B) escritorio 98
G = "#c0c0c0"      # gris de ventana
G_HI = "#ffffff"
G_SH = "#808080"
G_DK = "#000000"
T1, T2 = "#3b1a78", "#a371f7"   # barra de título (morado)
DESK = "#4a3a86"
UI = "Tahoma,'MS Sans Serif','Microsoft Sans Serif',Verdana,Arial,sans-serif"

W98_DEFS = (f'<linearGradient id="tb" x1="0" x2="1"><stop offset="0" stop-color="{T1}"/><stop offset="1" stop-color="{T2}"/></linearGradient>'
            f'<linearGradient id="tbi" x1="0" x2="1"><stop offset="0" stop-color="#7b7b7b"/><stop offset="1" stop-color="#b5b5b5"/></linearGradient>')
W98_CSS = f".ui{{font-family:{UI}}} .vt{{font-family:'VT',monospace}} .blink{{animation:blink 1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}"


def bevel(x, y, w, h, fill=G, inset=False):
    a, b = (G_SH, G_HI) if inset else (G_HI, G_DK)
    c, d = ("#000", "#dfdfdf") if inset else ("#dfdfdf", G_SH)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
            f'<path d="M{x} {y + h}V{y}H{x + w}" fill="none" stroke="{a}"/>'
            f'<path d="M{x} {y + h}H{x + w}V{y}" fill="none" stroke="{b}"/>'
            f'<path d="M{x + 1} {y + h - 1}V{y + 1}H{x + w - 1}" fill="none" stroke="{c}"/>'
            f'<path d="M{x + 1} {y + h - 1}H{x + w - 1}V{y + 1}" fill="none" stroke="{d}"/>')


def title_buttons(x, y):
    """Botones _ □ X de la barra de título; x = borde derecho."""
    out = []
    for i, g in enumerate(["min", "max", "close"]):
        bx = x - 54 + i * 18 + (2 if g == "close" else 0)
        out.append(bevel(bx, y, 16, 14))
        if g == "min":
            out.append(f'<rect x="{bx + 4}" y="{y + 9}" width="6" height="2" fill="#000"/>')
        elif g == "max":
            out.append(f'<rect x="{bx + 3.5}" y="{y + 2.5}" width="9" height="8" fill="none" stroke="#000"/><rect x="{bx + 3}" y="{y + 2}" width="10" height="2" fill="#000"/>')
        else:
            out.append(f'<path d="M{bx + 4} {y + 3}l8 8m0 -8l-8 8" stroke="#000" stroke-width="1.6"/>')
    return "".join(out)


def window(x, y, w, h, title, icon_color=T2, active=True):
    out = [bevel(x, y, w, h)]
    out.append(f'<rect x="{x + 3}" y="{y + 3}" width="{w - 6}" height="20" fill="url(#{"tb" if active else "tbi"})"/>')
    out.append(f'<rect x="{x + 6}" y="{y + 6}" width="14" height="14" fill="{icon_color}" stroke="#fff" stroke-width=".8"/>')
    out.append(f'<text class="ui" x="{x + 26}" y="{y + 18}" font-size="13" font-weight="700" fill="#fff">{esc(title)}</text>')
    out.append(title_buttons(x + w - 5, y + 6))
    return "".join(out)


def desk_icon(x, y, label, kind):
    """Icono de escritorio dibujado a mano (sin logos de nadie)."""
    g = []
    if kind == "pc":
        g += [f'<rect x="{x + 6}" y="{y}" width="36" height="28" fill="#dcdcdc" stroke="#000"/>',
              f'<rect x="{x + 10}" y="{y + 4}" width="28" height="19" fill="#1a6aa0"/>',
              f'<rect x="{x + 14}" y="{y + 30}" width="20" height="6" fill="#c0c0c0" stroke="#000"/>']
    elif kind == "bin":
        g += [f'<path d="M{x + 12} {y + 6}h24l-3 30h-18z" fill="#e8e8e8" stroke="#000"/>',
              f'<rect x="{x + 9}" y="{y + 2}" width="30" height="5" fill="#cfcfcf" stroke="#000"/>']
    elif kind == "folder":
        g += [f'<path d="M{x + 4} {y + 8}h14l4 4h22v24h-40z" fill="#f2cf5b" stroke="#000"/>']
    elif kind == "exe":
        g += [f'<rect x="{x + 6}" y="{y + 2}" width="36" height="34" fill="#fff" stroke="#000"/>',
              f'<rect x="{x + 6}" y="{y + 2}" width="36" height="7" fill="url(#tb)"/>',
              f'<text class="ui" x="{x + 24}" y="{y + 30}" font-size="17" font-weight="700" fill="{T1}" text-anchor="middle">V</text>']
    elif kind == "txt":
        g += [f'<path d="M{x + 10} {y}h20l8 8v28h-28z" fill="#fff" stroke="#000"/>'] + [
            f'<rect x="{x + 14}" y="{y + 12 + i * 5}" width="18" height="1.5" fill="#555"/>' for i in range(4)]
    g.append(f'<text class="ui" x="{x + 24}" y="{y + 54}" font-size="12" fill="#fff" text-anchor="middle">{label}</text>')
    return "".join(g)


def w98_desktop():
    h = 440
    b = [f'<rect width="{W}" height="{h}" fill="{DESK}"/>']
    icons = [("My Computer", "pc"), ("Recycle Bin", "bin"), ("Projects", "folder"), ("voldwyce.exe", "exe"), ("about.txt", "txt")]
    for i, (lab, k) in enumerate(icons):
        b.append(desk_icon(24, 22 + i * 80, lab, k))
    # ventana de fondo (inactiva)
    wx, wy, ww, wh = 200, 40, 420, 250
    b.append(window(wx, wy, ww, wh, "C:\\Projects", "#f2cf5b", active=False))
    b.append(bevel(wx + 6, wy + 28, ww - 12, wh - 34, "#fff", inset=True))
    for i, n in enumerate(["sparkloom", "tools", "web", "scripts"]):
        b.append(desk_icon(wx + 20 + i * 96, wy + 48, "", "folder"))
        b.append(f'<text class="ui" x="{wx + 44 + i * 96}" y="{wy + 112}" font-size="12" fill="#000" text-anchor="middle">{n}</text>')
    # ventana principal
    mx, my, mw, mh = 420, 92, 700, 300
    b.append(window(mx, my, mw, mh, "voldwyce.exe"))
    b.append(f'<text class="ui" x="{mx + 32}" y="{my + 100}" font-size="54" font-weight="700" fill="{T1}">Voldwyce</text>')
    b.append(f'<text class="ui" x="{mx + 34}" y="{my + 136}" font-size="19" fill="#000">Software Engineer  ·  Full-stack  ·  AI tooling</text>')
    b.append(f'<rect x="{mx + 34}" y="{my + 156}" width="{mw - 68}" height="1" fill="{G_SH}"/><rect x="{mx + 34}" y="{my + 157}" width="{mw - 68}" height="1" fill="#fff"/>')
    # barra de progreso
    b.append(f'<text class="ui" x="{mx + 34}" y="{my + 186}" font-size="13" fill="#000">Loading profile...</text>')
    b.append(bevel(mx + 34, my + 196, mw - 68, 22, "#fff", inset=True))
    blocks = "".join(f'<rect x="{mx + 38 + i * 14}" y="{my + 200}" width="11" height="14" fill="{T1}"/>' for i in range(44))
    b.append(f'<g clip-path="url(#pb)">{blocks}</g>')
    # botones
    for i, (lab, x) in enumerate([("OK", mx + mw - 250), ("About...", mx + mw - 136)]):
        b.append(bevel(x, my + mh - 52, 100, 30))
        if i == 0:
            b.append(f'<rect x="{x + 4}" y="{my + mh - 48}" width="92" height="22" fill="none" stroke="#000" stroke-dasharray="1 1"/>')
        b.append(f'<text class="ui" x="{x + 50}" y="{my + mh - 32}" font-size="13" fill="#000" text-anchor="middle">{lab}</text>')
    # cursor que se mueve hacia OK
    cur = 'M0 0V17L4 13L7 20L9.5 19L6.5 12H12Z'
    ox, oy = mx + mw - 200, my + mh - 38
    b.append(f'<path d="{cur}" fill="#fff" stroke="#000"><animateTransform attributeName="transform" type="translate" '
             f'values="760 380;{ox} {oy};{ox} {oy};760 380" keyTimes="0;.45;.8;1" dur="7s" repeatCount="indefinite"/></path>')
    defs = W98_DEFS + (f'<clipPath id="pb"><rect x="{mx + 38}" y="{my + 200}" width="0" height="14">'
                       f'<animate attributeName="width" values="0;{mw - 76};{mw - 76}" keyTimes="0;.7;1" dur="7s" repeatCount="indefinite"/></rect></clipPath>')
    write(ROOT / "win98/desktop.svg", W, h, "".join(b), W98_CSS, defs, font=False)


def w98_notepad():
    lines = [f"{k.title() + ':':<10} {v}" for k, v in ABOUT]
    lines = ["Hi! I'm voldwyce.", ""] + lines + ["", "Thanks for stopping by :)"]
    h = 70 + len(lines) * 28 + 30
    b = [window(0, 0, W, h, "about.txt - Notepad", "#ffffff")]
    for i, m in enumerate(["File", "Edit", "Search", "Help"]):
        b.append(f'<text class="ui" x="{12 + i * 58}" y="42" font-size="13" fill="#000"><tspan text-decoration="underline">{m[0]}</tspan>{m[1:]}</text>')
    b.append(bevel(4, 50, W - 8, h - 56, "#fff", inset=True))
    for i, ln in enumerate(lines):
        cur = '<tspan class="blink">|</tspan>' if i == len(lines) - 1 else ""
        b.append(f'<text class="vt" x="20" y="{86 + i * 28}" font-size="26" fill="#000" xml:space="preserve">{esc(ln)}{cur}</text>')
    write(ROOT / "win98/about.svg", W, h, "".join(b), W98_CSS, W98_DEFS)


def w98_bar(name, title, color):
    h = 30
    b = [bevel(0, 0, W, h), f'<rect x="3" y="3" width="{W - 6}" height="24" fill="url(#tb)"/>',
         f'<rect x="8" y="8" width="14" height="14" fill="{color}" stroke="#fff" stroke-width=".8"/>',
         f'<text class="ui" x="30" y="21" font-size="14" font-weight="700" fill="#fff">{esc(title)}</text>',
         title_buttons(W - 6, 8)]
    write(ROOT / f"win98/{name}.svg", W, h, "".join(b), W98_CSS, W98_DEFS, font=False)


def w98_taskbar():
    h = 40
    b = [f'<rect width="{W}" height="{h}" fill="{G}"/><rect width="{W}" height="1" fill="#dfdfdf"/><rect y="1" width="{W}" height="1" fill="#fff"/>']
    b.append(bevel(4, 6, 76, 28))
    b.append(f'<rect x="10" y="12" width="16" height="16" fill="url(#tb)"/><text class="ui" x="18" y="25" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">V</text>')
    b.append(f'<text class="ui" x="32" y="26" font-size="14" font-weight="700" fill="#000">Start</text>')
    b.append(f'<rect x="88" y="6" width="2" height="28" fill="{G_SH}"/>')
    for i, t in enumerate(["voldwyce.exe", "about.txt - Notepad", "C:\\Projects"]):
        x = 98 + i * 190
        b.append(bevel(x, 6, 180, 28, "#d6d6d6" if i == 0 else G, inset=(i == 0)))
        b.append(f'<text class="ui" x="{x + 10}" y="25" font-size="13" fill="#000" {"font-weight=\"700\"" if i == 0 else ""}>{esc(t)}</text>')
    b.append(bevel(W - 110, 6, 104, 28, G, inset=True))
    b.append(f'<text class="ui" x="{W - 58}" y="25" font-size="13" fill="#000" text-anchor="middle">12:00 PM</text>')
    write(ROOT / "win98/taskbar.svg", W, h, "".join(b), W98_CSS, W98_DEFS, font=False)


for d in ("retro", "win98"):
    for p in (ROOT / d).glob("*.svg") if (ROOT / d).exists() else []:
        p.unlink()
crt_about()
crt_stack()
for n, l in [("bar-about", " ABOUT "), ("bar-stack", " STACK "), ("bar-stats", " STATS "), ("bar-contrib", " CONTRIBUTIONS ")]:
    crt_bar(n, l)
crt_footer()
w98_desktop()
w98_notepad()
w98_bar("bar-stack", "Stack - Explorer", "#f2cf5b")
w98_bar("bar-stats", "System Properties", "#c0c0c0")
w98_bar("bar-contrib", "contributions.bmp - Paint", "#ff6a6a")
w98_taskbar()
