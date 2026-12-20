"""Imagen -> ASCII de color (conversor de Sparkloom) -> SVG animado para un README de GitHub.

Capas del SVG:
1. resplandor: imagen pequeña (una muestra por celda) difuminada, incrustada como PNG, que late despacio;
2. letras: una línea de texto por fila, con tramos de color (colores cuantizados para que pese poco);
3. destellos: las celdas más brillantes parpadean por grupos;
4. partículas: puntos que suben flotando (esporas, brasas, nieve, polvo).
"""
from __future__ import annotations

import base64
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))
import ascii_arte as aa  # noqa: E402

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def _font(text: str) -> str:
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
    return base64.b64encode(b.getvalue()).decode()


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _png_b64(arr: np.ndarray) -> str:
    b = io.BytesIO()
    Image.fromarray(arr).save(b, "PNG", optimize=True)
    return base64.b64encode(b.getvalue()).decode()


def a_svg(imagen: str, salida: str, ancho_px: int = 1192, cols: int = 200, perfil: str = "color",
          paleta: list[str] | None = None, particulas: int = 40, color_part: str = "#e9dcff",
          titulo: list[str] | None = None, subtitulo: str | None = None, linea: str | None = None,
          texto_pos: tuple[int, int] = (3, 2), cuantiza: int = 24, semilla: int = 3,
          grupos: dict | None = None, extra_svg=None, extra_chars: str = "", vacio: float = 0.0, glow_mask=None, **opts) -> dict:
    o = aa.opciones(perfil, ancho_px=ancho_px)
    o["cols"] = cols
    o.update({k: v for k, v in opts.items() if v is not None})
    vista = o.pop("vista")
    brillo_k = o.pop("brillo")
    cols = o.pop("cols")
    o.pop("charset_nombre", None)
    im = Image.open(imagen).convert("RGB")
    rej = aa.convertir([im], cols=cols, modo="letras", celda=(8, 16), recorte=False, paleta=paleta, **o)
    cs, rows = rej["charset"], rej["rows"]
    idx, fg, br = rej["idx"][0], rej["fg"][0].astype(int), rej["brillo"][0].astype(float) / 255

    cw = ancho_px / cols
    fs = cw / 0.602
    lh = fs * 1.188
    W, H = ancho_px, round(rows * lh)

    # superponer título/subtítulo en la rejilla (letras propias, en blanco)
    over = {}
    tr, tc = texto_pos
    if titulo:
        for i, ln in enumerate(titulo):
            for j, ch in enumerate(ln):
                if ch != " " and 0 <= tr + i < rows and 0 <= tc + j < cols:
                    over[(tr + i, tc + j)] = (ch, (255, 255, 255) if ch == "█" else (201, 166, 255))
    chars = np.array([[cs[k] for k in fila] for fila in idx], dtype="<U1")
    if vacio:
        lum = np.asarray(im.convert("L").resize((cols, rows), Image.BOX), np.float32) / 255
        chars[lum < vacio] = " "
        idx = np.where(lum < vacio, 0, idx)

    q = max(1, 256 // cuantiza)
    def qc(c):
        return tuple(min(255, (int(v) // q) * q + q // 2) for v in c)

    ocultas = set()
    grupos_svg = []
    for cls, mask in (grupos or {}).items():
        cel = [tuple(p) for p in np.argwhere(mask)]
        ocultas.update(cel)
        items = "".join(f'<text x="{c * cw:.1f}" y="{(r + 0.8) * lh:.1f}" fill="#{qc(fg[r,c])[0]:02x}{qc(fg[r,c])[1]:02x}{qc(fg[r,c])[2]:02x}">{_esc(chars[r, c])}</text>'
                        for r, c in cel if chars[r, c] != " ")
        if not cls.startswith("_"):
            grupos_svg.append(f'<g class="{cls}">{items}</g>')
    rows_svg = []
    for r in range(rows):
        spans, cur, buf = [], None, ""
        for c in range(cols):
            if (r, c) in over:
                ch, col = over[(r, c)]
            elif (r, c) in ocultas:
                ch, col = " ", cur if cur is not None else (0, 0, 0)
            else:
                ch, col = chars[r, c], qc(fg[r, c])
            if ch == " ":
                col = cur if cur is not None else col
            if cur is not None and col != cur and buf:
                spans.append(f'<tspan fill="#{cur[0]:02x}{cur[1]:02x}{cur[2]:02x}">{_esc(buf)}</tspan>')
                buf = ""
            cur = col
            buf += ch
        if buf.strip():
            spans.append(f'<tspan fill="#{cur[0]:02x}{cur[1]:02x}{cur[2]:02x}">{_esc(buf.rstrip())}</tspan>')
        if spans:
            rows_svg.append(f'<text x="0" y="{(r + 0.8) * lh:.2f}">{"".join(spans)}</text>')

    # resplandor: una muestra por celda, el navegador la estira y la difumina
    glow = (fg * br[..., None])
    if glow_mask is not None:
        glow = glow * np.where(glow_mask, 0.6, 1.0)[..., None]
    glow = glow.clip(0, 255).astype(np.uint8)
    glow_b64 = _png_b64(glow)

    # destellos: celdas brillantes en 3 grupos que parpadean desfasados
    rng = np.random.default_rng(semilla)
    bright = np.argwhere((br > 0.55) & (idx > 0))
    rng.shuffle(bright)
    flick = []
    for g in range(3):
        sel = bright[g::3][:120]
        items = "".join(f'<text x="{c * cw:.1f}" y="{(r + 0.8) * lh:.1f}" fill="#ffffff">{_esc(chars[r, c])}</text>'
                        for r, c in sel if (r, c) not in over and (r, c) not in ocultas)
        flick.append(f'<g class="fl" style="animation-delay:-{g * 1.1:.1f}s">{items}</g>')

    parts = []
    for _ in range(particulas):
        x = rng.uniform(0, W)
        y = rng.uniform(H * 0.35, H)
        d = rng.uniform(6, 14)
        parts.append(f'<text class="pt" style="animation-duration:{d:.1f}s;animation-delay:-{rng.uniform(0, d):.1f}s" '
                     f'x="{x:.0f}" y="{y:.0f}" fill="{color_part}">{rng.choice(list("·•.*"))}</text>')

    extra = []
    if subtitulo:
        y0 = (tr + (len(titulo) if titulo else 0) + 1.7) * lh
        extra.append(f'<text class="big" x="{tc * cw:.1f}" y="{y0:.1f}" fill="#eee4ff">{_esc(subtitulo)}</text>')
        if linea:
            extra.append(f'<text class="big" x="{tc * cw:.1f}" y="{y0 + fs * 2.3:.1f}" fill="#b893ff">{_esc(linea)}'
                         f'<tspan class="blink" fill="#ffffff"> █</tspan></text>')

    alltext = "".join(chars.flatten()) + "".join(ch for ch, _ in over.values()) + (subtitulo or "") + (linea or "") + "·•.*█" + extra_chars
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><filter id="bl" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="{cw * 2.4:.1f}"/></filter></defs>
<style>@font-face{{font-family:'M';src:url(data:font/woff2;base64,{_font(alltext)}) format('woff2');}}
text{{font-family:'M',monospace;font-size:{fs:.2f}px;white-space:pre;font-variant-ligatures:none}}
.big{{font-size:{fs * 1.7:.1f}px}}
.glow{{animation:gl 6s ease-in-out infinite}}@keyframes gl{{0%,100%{{opacity:.38}}50%{{opacity:.62}}}}
.fl{{opacity:0;animation:fl 3.3s ease-in-out infinite}}@keyframes fl{{0%,100%{{opacity:0}}50%{{opacity:.85}}}}
.pt{{animation:pt 9s linear infinite}}@keyframes pt{{0%{{transform:translate(0,0);opacity:0}}15%{{opacity:.9}}100%{{transform:translate(18px,-{H * 0.5:.0f}px);opacity:0}}}}
.blink{{animation:bk 2.2s steps(1) infinite}}@keyframes bk{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect width="{W}" height="{H}" fill="#07070a"/>
<image class="glow" href="data:image/png;base64,{glow_b64}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="none" filter="url(#bl)" style="image-rendering:auto"/>
{"".join(rows_svg)}
{"".join(flick)}
{"".join(parts)}
{"".join(grupos_svg)}
{"".join(extra)}
{extra_svg(dict(W=W, H=H, cw=cw, lh=lh, fs=fs)) if callable(extra_svg) else (extra_svg or '')}
</svg>'''
    Path(salida).write_text(svg, encoding="utf-8")
    return {"W": W, "H": H, "kb": len(svg) / 1024, "rows": rows, "cols": cols}


if __name__ == "__main__":
    print(a_svg(sys.argv[1], sys.argv[2]))
