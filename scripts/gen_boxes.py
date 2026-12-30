"""Genera las cajas ASCII dinámicas del perfil: lenguajes (desde la API de GitHub) y proyectos."""
import base64, json, os, urllib.request
from pathlib import Path

USER = "Voldwyce"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "ascii"
FONT = base64.b64encode((Path(__file__).parent / "mono.woff2").read_bytes()).decode()
W, BG = 1200, "#0a0612"
C1, C2, C3, C4, TXT = "#3b2a5e", "#6b4f9e", "#a371f7", "#e9dcff", "#c9a6ff"
FS, LH, CH = 18, 28, 18 * 0.602
IGNORAR = {"ShaderLab", "HLSL", "GLSL", "Batchfile", "Makefile", "Dockerfile", "PowerShell"}
PROYECTOS = [
    ("sparkloom", "AI asset pipeline for games: concept → 3D / pixel art / ASCII", ""),
    ("urfungi", "Android app for mushroom lovers · Kotlin · Jetpack Compose · Firebase", ""),
    ("lords-of-steel", "tactical turn-based RPG with classes and skills · Java", ""),
    ("python-tools", "handy Python scripts: PDF compression, encryption, utilities", ""),
    ("quantumdoor", "did I close the door? real-time 3D worlds · three.js · GLSL", "new"),
    ("voldwyce.github.io", "retro CRT terminal website · three.js", ""),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def lenguajes():
    cache = OUT / "langs.json"
    try:
        tot = {}
        for repo in api(f"/users/{USER}/repos?per_page=100&type=owner"):
            if repo["fork"] or repo["archived"] or repo["private"]:
                continue
            for k, v in api(f"/repos/{USER}/{repo['name']}/languages").items():
                if k not in IGNORAR:
                    tot[k] = tot.get(k, 0) + v
        if tot:
            cache.write_text(json.dumps(tot, indent=1))
    except Exception as e:  # sin red: se usa lo último guardado
        print("API:", e)
        tot = json.loads(cache.read_text()) if cache.exists() else {}
    s = sum(tot.values()) or 1
    return sorted(((k, v / s) for k, v in tot.items()), key=lambda x: -x[1])[:6]


def box(name, title, rows, extra=""):
    ncol = int((W - 24) / CH)
    h = 70 + len(rows) * LH + 30
    b = [f'<text x="12" y="30" fill="{C2}">{esc("┌─[ " + title + " ]" + "─" * (ncol - len(title) - 7) + "┐")}</text>']
    y = 30 + FS * 1.188
    while y <= h - 30:
        b.append(f'<text x="12" y="{y:.1f}" fill="{C2}">│</text><text x="{12 + (ncol - 1) * CH:.1f}" y="{y:.1f}" fill="{C2}">│</text>')
        y += FS * 1.188
    b.append(f'<text x="12" y="{h - 14}" fill="{C2}">{"└" + "─" * (ncol - 2) + "┘"}</text>')
    for k, (html, d) in enumerate(rows):
        b.append(f'<text class="ty" style="animation-delay:{d:.2f}s" x="44" y="{30 + (k + 1.4) * LH:.0f}" fill="{TXT}">{html}</text>')
    css = (f"@font-face{{font-family:'M';src:url(data:font/woff2;base64,{FONT}) format('woff2');}}"
           f"text{{font-family:'M',monospace;font-size:{FS}px;white-space:pre;font-variant-ligatures:none}}"
           ".ty{opacity:0;animation:ty .01s forwards}@keyframes ty{to{opacity:1}}"
           ".bl{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           ".gr{animation:ty .01s forwards,gr 1.1s ease-out both}@keyframes gr{from{transform:scaleX(0)}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important}}")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
           f'<style>{css}</style><rect width="{W}" height="{h}" fill="{BG}"/>{"".join(b)}{extra}</svg>')
    (OUT / name).write_text(svg, encoding="utf-8")


def caja_lenguajes(langs):
    rows = [(f'<tspan fill="{C3}">$</tspan> gh langs --top 6 --public', 0.1), ("", 0.2)]
    t, ancho, bars = 0.4, 52, []
    for k, p in langs:
        n = max(1, round(p * ancho))
        rows.append((f'<tspan fill="{C4}">{esc(k[:14]):<14}</tspan> {" " * ancho}  <tspan fill="{C4}">{p * 100:5.1f}%</tspan>', t))
        y = 30 + (len(rows) - 1 + 1.4) * LH
        x0 = 44 + 15 * CH
        bars.append(f'<rect class="ty" style="animation-delay:{t:.2f}s" x="{x0:.1f}" y="{y - 15:.1f}" width="{ancho * CH:.1f}" height="18" fill="{C1}"/>'
                    f'<rect class="ty gr" style="animation-delay:{t:.2f}s;transform-origin:{x0:.1f}px 0" x="{x0:.1f}" y="{y - 15:.1f}" width="{n * CH:.1f}" height="18" fill="{C3}"/>')
        t += 0.2
    rows += [("", t), (f'<tspan fill="{C3}">$</tspan> <tspan class="bl" fill="{C4}">█</tspan>', t + 0.2)]
    box("langs.svg", "languages", rows, "".join(bars))


def caja_proyectos():
    rows = [(f'<tspan fill="{C3}">$</tspan> ls ~/projects -l', 0.1), ("", 0.2)]
    t = 0.4
    for nom, desc, tag in PROYECTOS:
        marca = f'  <tspan fill="{C3}">[{tag}]</tspan>' if tag else ""
        rows.append((f'<tspan fill="{C3}">◆</tspan> <tspan fill="{C4}">{nom:<19}</tspan><tspan fill="{C2}">→</tspan> '
                     f'<tspan fill="{TXT}">{esc(desc)}</tspan>{marca}', t))
        t += 0.22
    rows += [("", t), (f'<tspan fill="{C2}">{len(PROYECTOS)} projects · more at github.com/{USER}</tspan>', t + 0.15)]
    box("projects.svg", "projects", rows)





# ---------------------------------------------------------------- pieles retro (CRT) y Win98
VT = base64.b64encode((Path(__file__).parent / "vt323.woff2").read_bytes()).decode()   # VT323, licencia OFL
P_BG, P_GLOW, P_TXT, P_DIM, P_ACC = "#0a0612", "#c9a6ff", "#b893ff", "#6b4f9e", "#a371f7"


def svg_out(path, w, h, body, css, defs=""):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>'
                    f"<style>@font-face{{font-family:'VT';src:url(data:font/woff2;base64,{VT}) format('woff2');}}"
                    f".vt{{font-family:'VT',monospace;white-space:pre}}{css}</style>{body}</svg>", encoding="utf-8")


def langs_retro(langs):
    defs = (f'<radialGradient id="screen" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#1a0f2e"/><stop offset="1" stop-color="{P_BG}"/></radialGradient>'
            '<pattern id="sl" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity=".35"/></pattern>'
            '<radialGradient id="vg" cx="50%" cy="50%" r="70%"><stop offset=".65" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".7"/></radialGradient>'
            '<filter id="ph" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="0.9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    css = (".fl{animation:fl 4s infinite}@keyframes fl{0%,100%{opacity:1}50%{opacity:.86}52%{opacity:1}}"
           ".ln{opacity:0;animation:ln .01s forwards}@keyframes ln{to{opacity:1}}"
           ".gr{transform-box:fill-box;animation:ln .01s forwards,gr 1.1s ease-out both}@keyframes gr{from{transform:scaleX(0)}}"
           ".blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           ".roll{animation:roll 6s linear infinite}@keyframes roll{from{transform:translateY(-80px)}to{transform:translateY(500px)}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important}}")
    rows, y, t = [], 62, 0.15
    rows.append(f'<text class="vt ln" style="animation-delay:{t:.2f}s" x="44" y="{y}" font-size="28" fill="{P_TXT}">C:\\VOLDWYCE&gt; LANGSTAT /TOP:6 /PUBLIC</text>')
    y += 48
    x0, bw = 330, 640
    for k, p in langs:
        t += 0.25
        rows.append(f'<text class="vt ln" style="animation-delay:{t:.2f}s" x="44" y="{y}" font-size="28" fill="{P_GLOW}">{esc(k.upper()[:14])}</text>'
                    f'<rect class="ln" style="animation-delay:{t:.2f}s" x="{x0}" y="{y - 20}" width="{bw}" height="22" fill="{P_DIM}" opacity=".35"/>'
                    f'<rect class="gr" style="animation-delay:{t:.2f}s" x="{x0}" y="{y - 20}" width="{max(4, bw * p):.1f}" height="22" fill="{P_ACC}"/>'
                    f'<text class="vt ln" style="animation-delay:{t:.2f}s" x="{x0 + bw + 26}" y="{y}" font-size="28" fill="{P_TXT}">{p * 100:5.1f}%</text>')
        y += 36
    y += 14
    rows.append(f'<text class="vt ln" style="animation-delay:{t + 0.3:.2f}s" x="44" y="{y}" font-size="28" fill="{P_TXT}">C:\\VOLDWYCE&gt; <tspan class="blink" fill="{P_GLOW}">█</tspan></text>')
    h = y + 46
    body = (f'<rect width="{W}" height="{h}" rx="18" fill="#14101c"/><rect x="10" y="10" width="{W - 20}" height="{h - 20}" rx="14" fill="url(#screen)"/>'
            f'<g class="fl" filter="url(#ph)">{"".join(rows)}</g>'
            f'<rect class="roll" x="10" y="0" width="{W - 20}" height="60" fill="{P_ACC}" opacity=".05"/>'
            f'<rect x="10" y="10" width="{W - 20}" height="{h - 20}" rx="14" fill="url(#sl)"/><rect x="10" y="10" width="{W - 20}" height="{h - 20}" rx="14" fill="url(#vg)"/>')
    svg_out(ROOT / "assets" / "retro" / "langs.svg", W, h, body, css, defs)


G, G_HI, G_SH, G_DK, T1, T2 = "#c0c0c0", "#ffffff", "#808080", "#000000", "#3b1a78", "#a371f7"
UI = "Tahoma,'MS Sans Serif','Microsoft Sans Serif',Verdana,Arial,sans-serif"


def bevel(x, y, w, h, fill=G, inset=False):
    a, b = (G_SH, G_HI) if inset else (G_HI, G_DK)
    c, d = ("#000", "#dfdfdf") if inset else ("#dfdfdf", G_SH)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
            f'<path d="M{x} {y + h}V{y}H{x + w}" fill="none" stroke="{a}"/><path d="M{x} {y + h}H{x + w}V{y}" fill="none" stroke="{b}"/>'
            f'<path d="M{x + 1} {y + h - 1}V{y + 1}H{x + w - 1}" fill="none" stroke="{c}"/><path d="M{x + 1} {y + h - 1}H{x + w - 1}V{y + 1}" fill="none" stroke="{d}"/>')


def langs_win98(langs):
    w, x, y = W - 40, 20, 14
    h = 84 + len(langs) * 40
    out = [bevel(x, y, w, h)]
    out.append(f'<rect x="{x + 3}" y="{y + 3}" width="{w - 6}" height="20" fill="url(#tb)"/>'
               f'<rect x="{x + 6}" y="{y + 6}" width="14" height="14" fill="{T2}" stroke="#fff" stroke-width=".8"/>'
               f'<text class="ui" x="{x + 26}" y="{y + 18}" font-size="13" font-weight="700" fill="#fff">Language Usage - System Monitor</text>')
    for i, g in enumerate(["min", "max", "close"]):
        bx = x + w - 59 + i * 18 + (2 if g == "close" else 0)
        out.append(bevel(bx, y + 6, 16, 14))
        if g == "min":
            out.append(f'<rect x="{bx + 4}" y="{y + 15}" width="6" height="2" fill="#000"/>')
        elif g == "max":
            out.append(f'<rect x="{bx + 3.5}" y="{y + 8.5}" width="9" height="8" fill="none" stroke="#000"/><rect x="{bx + 3}" y="{y + 8}" width="10" height="2" fill="#000"/>')
        else:
            out.append(f'<path d="M{bx + 4} {y + 9}l8 8m0 -8l-8 8" stroke="#000" stroke-width="1.6"/>')
    out.append(f'<text class="ui" x="{x + 20}" y="{y + 52}" font-size="14" fill="#000">Public repositories · top {len(langs)} languages</text>')
    ry, bx0, bw = y + 72, x + 190, w - 330
    for k, p in langs:
        segs = max(1, round(p * 46))
        out.append(f'<text class="ui" x="{x + 20}" y="{ry + 17}" font-size="15" fill="#000">{esc(k)}</text>')
        out.append(bevel(bx0, ry, bw, 24, fill="#fff", inset=True))
        seg_w = (bw - 6) / 46
        out.append("".join(f'<rect class="sg" style="animation-delay:{0.2 + j * 0.02:.2f}s" x="{bx0 + 3 + j * seg_w:.1f}" y="{ry + 3}" width="{seg_w - 2:.1f}" height="18" fill="{T1}"/>' for j in range(segs)))
        out.append(f'<text class="ui" x="{bx0 + bw + 18}" y="{ry + 17}" font-size="15" fill="#000">{p * 100:.1f} %</text>')
        ry += 40
    defs = f'<linearGradient id="tb" x1="0" x2="1"><stop offset="0" stop-color="{T1}"/><stop offset="1" stop-color="{T2}"/></linearGradient>'
    css = (f".ui{{font-family:{UI}}}.sg{{opacity:0;animation:sg .01s forwards}}@keyframes sg{{to{{opacity:1}}}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important}}")
    svg_out(ROOT / "assets" / "win98" / "langs.svg", W, h + 26, "".join(out), css, defs)


if __name__ == "__main__":
    L = lenguajes()
    caja_lenguajes(L)
    langs_retro(L)
    langs_win98(L)
    caja_proyectos()
