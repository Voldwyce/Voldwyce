import cv2, numpy as np, os
SRC="concepts/perfil_espacio/concept/concept_03.png"
im=cv2.imread(SRC).astype(np.float32); H,W=im.shape[:2]; cx,cy,R=1063,380,328
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
X=(xx-cx)/R; Y=(yy-cy)/R; D=X*X+Y*Y; disk=D<0.995; Z=np.sqrt(np.clip(1-D,0,1))
lat=np.arcsin(np.clip(-Y,-1,1)); lon=np.arctan2(X,Z)
a,e=np.radians(-38),np.radians(12); Lv=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])
shade=np.clip(X*Lv[0]+(-Y)*Lv[1]+Z*Lv[2],0,1)**0.9*0.95+0.05
alb=im/np.maximum(shade,0.3)[...,None]
# textura 360: franja iluminada S (lon -65..+40) normalizada por columnas, 4 copias (normal, volteo V, H, HV) con fundidos
L0=-65; SP=105; TW,TH=1440,600
la=np.pi/2-(np.arange(TH)+.5)/TH*np.pi
nS=int(TW*SP/360)
lo=np.radians(L0+np.arange(nS)/nS*SP); LO,LA=np.meshgrid(lo,la)
sx=cx+R*np.cos(LA)*np.sin(LO); sy=cy-R*np.sin(LA)
S=cv2.remap(alb,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
med=cv2.medianBlur(S.clip(0,255).astype(np.uint8),7).astype(np.float32); S=np.minimum(S,med*1.35+12)
cm=cv2.GaussianBlur(S.mean(axis=(0,2))[None,:],(0,0),25)[0]
S=S*(np.median(cm)/np.maximum(cm,1))[None,:,None]
segs=[S,S[::-1],S[:,::-1],S[::-1,::-1]]
step=TW//4; fade=nS-step                      # solape
tex=np.zeros((TH,TW,3),np.float32); wsum=np.zeros((1,TW,1),np.float32)
for k,seg in enumerate(segs):
    w=np.ones(nS,np.float32); r=np.linspace(0,1,fade); w[:fade]=r; w[-fade:]=np.minimum(w[-fade:],r[::-1])
    cols=(k*step+np.arange(nS))%TW
    np.add.at(tex,(slice(None),cols),seg*w[None,:,None]); np.add.at(wsum,(slice(None),cols),w[None,:,None])
tex=tex/np.maximum(wsum,1e-3)
# anillo delante
E=np.load("/tmp/ellipses.npy")
def inside(ex,ey,w,h,ang):
    t=np.radians(ang); dx=xx-ex; dy=yy-ey
    u=dx*np.cos(t)+dy*np.sin(t); v=-dx*np.sin(t)+dy*np.cos(t)
    return (u/(w/2))**2+(v/(h/2))**2<1, u, v
o_in,_,_=inside(*E[:5]); i_in,u,v=inside(*E[5:])
band=o_in&~i_in
# lado cercano: por debajo del eje mayor del anillo exterior
t=np.radians(E[4]); dx=xx-E[0]; dy=yy-E[1]
front=band&((-dx*np.sin(t)+dy*np.cos(t))*0+(dy - np.tan(np.radians(E[4]-90))*dx)>0)
front=cv2.GaussianBlur((front&disk).astype(np.float32),(0,0),2)
N=int(os.environ.get("N","36")); os.makedirs("frames_planeta",exist_ok=True)
for i in range(N):
    off=i/N*2*np.pi
    uu=((lon+off)%(2*np.pi))/(2*np.pi)*TW; vv=(np.pi/2-lat)/np.pi*TH
    al=cv2.remap(tex,uu.astype(np.float32),vv.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    pl=np.clip(al*shade[...,None],0,255)
    f=im.copy(); m=disk[...,None]
    f=np.where(m,pl,im); f=f*(1-front[...,None])+im*front[...,None]
    # borde suave del disco
    cv2.imwrite(f"frames_planeta/f{i:03d}.png",f.astype(np.uint8))
np.save("frames_planeta/disk.npy",disk); np.save("frames_planeta/front.npy",front>0.5)
print("ok",N)
