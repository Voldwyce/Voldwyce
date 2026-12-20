import numpy as np, pyfiglet, prep, random
from ascii_svg import a_svg
U="concepts/"
T=[l for l in pyfiglet.figlet_format('VOLDWYCE',font='ansi_shadow').rstrip('\n').split('\n') if l.strip()]
SUB="Software Engineer · Full-stack · AI tooling"; LIN="$ whoami  voldwyce"
SX,SY=1192/1344,670/768           # px imagen original -> px SVG
def P(x,y): return f"{x*SX:.1f},{y*SY:.1f}"
ROWS,COLS=57,200
def caja(c0,c1,r0,r1):
    m=np.zeros((ROWS,COLS),bool); m[r0:r1+1,c0:c1+1]=True; return m
def esc(t): return t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

# ---------------- ESCRITORIO ----------------
CODE=["def build(idea):","  plan = think(idea)","  for step in plan:","    ship(step)","  return 'done'","",
      "class Voldwyce:","  stack = [py, ts,","    cs, java, lua]","  def run(self):","    while alive:","      learn()",
      "      create()","","$ git push","✓ deployed","",">>> import ai",">>> ai.assist()","ok"]
def ex_escritorio(d):
    fs,lh=d["fs"],d["lh"]; out=['<style>.scr{animation:sc 14s linear infinite}@keyframes sc{to{transform:translateY(-'
        f'{len(CODE)*lh:.2f}px)}}}}.rn{{animation:rn linear infinite}}@keyframes rn{{0%{{transform:translateY(-60px);opacity:0}}10%{{opacity:.8}}100%{{transform:translateY({330*SY:.0f}px);opacity:0}}}}'
        '.wl{animation:wl 4s steps(1) infinite}@keyframes wl{0%,100%{opacity:1}43%{opacity:.15}57%{opacity:1}}'
        '.led{animation:led 1.6s ease-in-out infinite}@keyframes led{50%{opacity:.15}}</style>']
    pant=[("s1",[(903,365),(1018,370),(1016,478),(903,470)],905,372,0),
          ("s2",[(1062,390),(1163,420),(1163,540),(1062,500)],1066,398,13)]
    out.append("<defs>"+"".join(f'<clipPath id="{n}"><polygon points="{" ".join(P(*p) for p in pts)}"/></clipPath>' for n,pts,*_ in pant)+
               f'<clipPath id="win"><rect x="{1060*SX:.0f}" y="{115*SY:.0f}" width="{90*SX:.0f}" height="{320*SY:.0f}"/><rect x="{1167*SX:.0f}" y="{110*SY:.0f}" width="{108*SX:.0f}" height="{325*SY:.0f}"/></clipPath>'
               '<filter id="sg"><feGaussianBlur stdDeviation="3"/></filter></defs>')
    for n,pts,x0,y0,sk in pant:
        poly=" ".join(P(*p) for p in pts)
        out.append(f'<polygon points="{poly}" fill="#061820" stroke="#4ff3ff" stroke-width="1.2" opacity=".95"/>'
                   f'<polygon points="{poly}" fill="none" stroke="#4ff3ff" stroke-width="5" opacity=".45" filter="url(#sg)"/>')
        lines="".join(f'<text x="0" y="{(i+1)*lh:.2f}" fill="{"#ffd37a" if l.startswith(("$",">>>","✓")) else "#8ff6ff"}" style="font-size:{fs*0.82:.2f}px">{esc(l)}</text>'
                      for i,l in enumerate(CODE*2))
        off = 5 if n=="s1" else 0
        out.append(f'<g clip-path="url(#{n})"><g transform="translate({x0*SX:.1f},{y0*SY:.1f}) skewY({sk})">'
                   f'<g class="scr" style="animation-delay:-{off}s">{lines}</g></g></g>')
    random.seed(4); drops=[]
    for _ in range(70):
        x=random.uniform(1060,1275)*SX; y=random.uniform(110,300)*SY; dur=random.uniform(.9,1.8)
        drops.append(f'<text class="rn" x="{x:.0f}" y="{y:.0f}" fill="#d9ccff" style="animation-duration:{dur:.2f}s;animation-delay:-{random.uniform(0,dur):.2f}s">{random.choice(["|","¦",":","|"])}</text>')
    out.append(f'<g clip-path="url(#win)" opacity=".95">{"".join(drops)}</g>')
    for i,(x,y) in enumerate([(1062,307),(1078,335),(1245,268),(1245,345),(1180,280),(1210,355),(1238,250)]):
        out.append(f'<rect class="wl" style="animation-delay:-{i*1.3:.1f}s;animation-duration:{3+i%4}s" x="{x*SX-3:.0f}" y="{y*SY-3:.0f}" width="6" height="6" fill="#ffcf8a" filter="url(#sg)"/>')
    out.append(f'<circle class="led" cx="{1155*SX:.0f}" cy="{553*SY:.0f}" r="2" fill="#7dff9a"/><circle class="led" style="animation-delay:-.7s" cx="{1200*SX:.0f}" cy="{545*SY:.0f}" r="2" fill="#ff6ad5"/>')
    return "".join(out)

import cv2
_o=cv2.imread(U+"perfil_espacio/concept/concept_03.png"); _g=cv2.cvtColor(_o,cv2.COLOR_BGR2GRAY); _h=cv2.cvtColor(_o,cv2.COLOR_BGR2HSV)
_w=((_g>110)&(_h[...,1]<90)).astype(np.float32)
_cell=cv2.resize(_w,(COLS,ROWS),interpolation=cv2.INTER_AREA)
def blanco(c0,c1,r0,r1):
    m=(_cell>0.06)&caja(c0,c1,r0,r1)
    return cv2.dilate(m.astype(np.uint8),np.ones((2,2),np.uint8)).astype(bool)&caja(c0,c1,r0,r1)
# ---------------- ESPACIO ----------------
def ex_espacio(d):
    W,H=d["W"],d["H"]; cx,cy=1020*SX,350*SY
    out=['<style>.astro{animation:as 7s ease-in-out infinite;transform-box:fill-box;transform-origin:center}'
         '@keyframes as{0%,100%{transform:translate(0,0) rotate(0)}50%{transform:translate(4px,-9px) rotate(-4deg)}}'
         '.sat{animation:sa 11s ease-in-out infinite}@keyframes sa{0%,100%{transform:translate(0,0)}50%{transform:translate(-10px,4px)}}'
         '.vx{animation:vx 5s ease-out infinite;transform-box:fill-box;transform-origin:center;opacity:0}'
         '@keyframes vx{0%{transform:scale(.15);opacity:.9}100%{transform:scale(1.25);opacity:0}}'
         '.tw{animation:tw ease-in-out infinite}@keyframes tw{0%,100%{opacity:.1}50%{opacity:1}}'
         '.sh{animation:sh 9s linear infinite;opacity:0}@keyframes sh{0%,82%{transform:translate(0,0);opacity:0}84%{opacity:1}92%{transform:translate(420px,150px);opacity:0}100%{opacity:0}}'
         '.bl{animation:bl 1.4s steps(1) infinite}@keyframes bl{50%{opacity:0}}</style>'
         '<defs><filter id="vb"><feGaussianBlur stdDeviation="2.2"/></filter></defs>']
    for i in range(3):
        out.append(f'<ellipse class="vx" style="animation-delay:-{i*5/3:.2f}s" cx="{cx:.0f}" cy="{cy:.0f}" rx="{120*SX:.0f}" ry="{82*SY:.0f}" fill="none" stroke="#d6a8ff" stroke-width="2" filter="url(#vb)"/>')
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="7" fill="#f2d9ff" filter="url(#vb)" class="tw" style="animation-duration:3s"/>')
    random.seed(9)
    for _ in range(55):
        x=random.uniform(0,0.55)*W; y=random.uniform(0,1)*H
        if x<480 and y<210: continue
        dur=random.uniform(2,6)
        out.append(f'<text class="tw" x="{x:.0f}" y="{y:.0f}" fill="#e9dcff" style="animation-duration:{dur:.1f}s;animation-delay:-{random.uniform(0,dur):.1f}s">{random.choice("+*·.✦")}</text>')
    out.append(f'<g class="sh"><text x="{60}" y="{30}" fill="#ffffff">·:-=≡*</text></g>')
    out.append(f'<circle class="bl" cx="{700*SX:.0f}" cy="{233*SY:.0f}" r="2.2" fill="#ff5a7a"/>')
    return "".join(out)

def run(k, src, extra, grupos=None, chars="", gamma=0.55, **kw):
    prep.prep(U+src, f"prep/{k}.png", gamma=gamma)
    r=a_svg(f"prep/{k}.png", f"escenas/{k}_pro.svg", cols=COLS, titulo=T, subtitulo=SUB, linea=LIN,
            texto_pos=(5,4), grupos=grupos, extra_svg=extra, extra_chars=chars, **kw)
    print(k, r)

allcode="".join(CODE)
run("escritorio","perfil_escritorio/concept/concept_03.png",ex_escritorio,chars=allcode+"|¦:")
run("espacio","perfil_espacio/concept/concept_03.png",ex_espacio,
    grupos={"astro":blanco(96,111,27,38),"sat":blanco(86,106,15,22)},chars="+*·.✦:-=≡",gamma=0.85,vacio=0.10)
