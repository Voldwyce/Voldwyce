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
    ("sparkloom", "AI asset pipeline for games: concept → 3D / pixel art / ASCII", "soon"),
    ("urfungi", "Android app for mushroom lovers · Kotlin · Jetpack Compose · Firebase", ""),
    ("lords-of-steel", "tactical turn-based RPG with classes and skills · Java", ""),
    ("python-tools", "handy Python scripts: PDF compression, encryption, utilities", ""),
    ("quantumdoor", "Anomalía Cuántica, a small browser experience · JS", ""),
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


def caja_lenguajes():
    rows = [(f'<tspan fill="{C3}">$</tspan> gh langs --top 6 --public', 0.1), ("", 0.2)]
    t, ancho, bars = 0.4, 52, []
    for k, p in lenguajes():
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


if __name__ == "__main__":
    caja_lenguajes()
    caja_proyectos()
