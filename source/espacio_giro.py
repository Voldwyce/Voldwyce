import numpy as np, cv2, random, pyfiglet, glob
from PIL import Image
import ascii_arte as aa, prep
from ascii_svg import a_svg, _esc
import escenas_pro as ep                    # reutiliza blanco(), caja(), constantes
N=len(glob.glob("frames_planeta/f*.png")); PER=float(__import__("os").environ.get("PER","14"))
COLS,ROWS=200,57; GAMMA=0.85; VACIO=0.10
o=aa.opciones("color",ancho_px=1192); o["cols"]=COLS
for k in ("vista","brillo","cols","charset_nombre"): o.pop(k,None)
IDX,FG,LUM=[],[],[]
for a0 in range(0,N,12):
    fr=[]
    for i in range(a0,min(N,a0+12)):
        prep.prep(f"frames_planeta/f{i:03d}.png", f"/tmp/pf{i:03d}.png", gamma=GAMMA)
        im_=Image.open(f"/tmp/pf{i:03d}.png").convert("RGB"); fr.append(im_)
        LUM.append(np.asarray(im_.convert("L").resize((COLS,ROWS),Image.BOX),np.float32)/255)
    rj=aa.convertir(fr,cols=COLS,modo="letras",celda=(8,16),recorte=False,**o)
    IDX+=list(rj["idx"]); FG+=list(rj["fg"]); cs=rj["charset"]; del fr, rj
rej={"idx":IDX,"fg":FG}
# celdas del planeta (sin el anillo de delante)
disk=np.load("frames_planeta/disk.npy").astype(np.float32); front=np.load("frames_planeta/front.npy").astype(np.float32)
dc=cv2.resize(disk,(COLS,ROWS),interpolation=cv2.INTER_AREA)>0.5
fc=cv2.resize(front,(COLS,ROWS),interpolation=cv2.INTER_AREA)>0.35
pm=dc&~fc
# celdas del anillo (fuera del planeta o delante)
E=np.load("/tmp/ellipses.npy"); yy,xx=np.mgrid[0:768,0:1344].astype(np.float32)
def ins(ex,ey,w,h,ang):
    t=np.radians(ang); dx=xx-ex; dy=yy-ey
    u=dx*np.cos(t)+dy*np.sin(t); v=-dx*np.sin(t)+dy*np.cos(t)
    return (u/(w/2))**2+(v/(h/2))**2<1
bandpx=(ins(*E[:5])&~ins(*E[5:])).astype(np.float32)
bc=cv2.resize(cv2.dilate(bandpx,np.ones((9,9),np.uint8)),(COLS,ROWS),interpolation=cv2.INTER_AREA)>0.3
astro=ep.blanco(96,111,27,38); sat=ep.blanco(86,106,15,22)
ring=bc&(~dc|fc)&~astro&~sat
q=256//24
def qc(c): return tuple(min(255,(int(v)//q)*q+q//2) for v in c)
cw=1192/COLS; fs=cw/0.602; lh=fs*1.188
allch=set()
groups=[]; masks=[]; cols_all=[]
from ascii_svg import _png_b64
rr,cc=np.nonzero(pm); R0,R1,C0,C1=rr.min(),rr.max(),cc.min(),cc.max()
for f in range(N):
    idx=rej["idx"][f]; fg=rej["fg"][f].astype(int)
    lum=LUM[f]
    rows=[]
    for r in range(R0,R1+1):
        line="".join(cs[idx[r,c]] if (pm[r,c] and lum[r,c]>=VACIO) else " " for c in range(C0,C1+1))
        if not line.strip(): continue
        lead=len(line)-len(line.lstrip()); allch.update(line)
        rows.append(f'<text x="{(C0+lead)*cw:.1f}" y="{(r+0.8)*lh:.2f}">{_esc(line.strip())}</text>')
    col=np.array([[qc(fg[r,c]) for c in range(C0,C1+1)] for r in range(R0,R1+1)],np.uint8)
    cols_all.append(col)
    masks.append(f'<mask id="m{f}" maskUnits="userSpaceOnUse" x="0" y="0" width="1192" height="670"><g fill="#fff">{"".join(rows)}</g></mask>')
    groups.append((f, f'" x="{C0*cw:.1f}" y="{R0*lh:.2f}" width="{(C1-C0+1)*cw:.1f}" height="{(R1-R0+1)*lh:.2f}" preserveAspectRatio="none" style="image-rendering:pixelated" mask="url(#m{f})"/></g>'))
import io, base64
big=Image.fromarray(np.concatenate(cols_all[::6],0)).quantize(colors=40,method=Image.Quantize.MEDIANCUT)
def pb(a):
    b=io.BytesIO(); Image.fromarray(a).quantize(palette=big,dither=Image.Dither.NONE).save(b,"PNG",optimize=True); return base64.b64encode(b.getvalue()).decode()
groups=[f'<g class="pf" style="animation-delay:-{PER*(N-f)/N + PER/N:.3f}s"><image href="data:image/png;base64,{pb(cols_all[f])}'+g for f,g in groups]
pct=100/N
def extra(d):
    W,H=d["W"],d["H"]
    css=(f'<style>.pf{{opacity:0;animation:pf {PER}s linear infinite}}'
         f'@keyframes pf{{0%{{opacity:0}}{pct:.4f}%{{opacity:1}}{2*pct:.4f}%{{opacity:0}}100%{{opacity:0}}}}'
         '.anillo{animation:an 11s ease-in-out infinite;transform-box:fill-box;transform-origin:center}'
         '@keyframes an{0%,100%{transform:translate(0,0) rotate(0deg)}50%{transform:translate(-2px,3px) rotate(.6deg)}}'
         '@media (prefers-reduced-motion:reduce){.pf:first-of-type{opacity:1}}</style>')
    # capa de planeta encima del fondo pero debajo del anillo: se inserta al final; el anillo delantero va en un grupo propio
    return css+"<defs>"+"".join(masks)+"</defs>"+"".join(groups)+ex_space(d)
def ex_space(d):
    s=ep.ex_espacio(d)
    # sin el pulso del vórtice
    import re
    s=re.sub(r'<ellipse class="vx".*?/>','',s); s=re.sub(r'<circle cx="[^"]+" cy="[^"]+" r="7"[^>]*/>','',s)
    return s
r=a_svg("/tmp/pf000.png","escenas/espacio_giro.svg",cols=COLS,titulo=ep.T,subtitulo=ep.SUB,linea="$ whoami  voldwyce",
        texto_pos=(5,4),vacio=VACIO,glow_mask=pm,
        grupos={"_planeta":pm,"_esquina":ep.caja(0,10,0,1),"astro":astro,"sat":sat,"anillo":ring},
        extra_svg=extra,extra_chars="".join(allch)+"+*·.✦:-=≡")
print(r)
