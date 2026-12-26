import cv2,numpy as np
from PIL import Image
# symbole Keepcool seul (image fournie par Flo)
SRC='/mnt/user-data/uploads/66f74c06-image.jpg'
im=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
fond=np.median(im[:40].reshape(-1,3),0)
S=4;CW,CH=174,130;MG=4;W,H=150*S,106*S  # MG : marge vide de chaque cote, sinon l'image voisine deborde
y,x=np.where(im.max(-1)>90);sy=im[y.min()-3:y.max()+4,x.min()-3:x.max()+4];print(sy.shape,fond)
vert=np.median(sy[(sy[...,1]-sy[...,0]>50)&(sy[...,1]>170)],0);lw=int(W*.76);lh=int(lw*sy.shape[0]/sy.shape[1]);sy=cv2.resize(sy,(lw,lh),interpolation=cv2.INTER_CUBIC)
bl=(np.minimum(sy[...,0],sy[...,2])>150)&(sy.min(-1)>170)
op=np.clip((sy[...,1]-fond[1]-20)/(vert[1]-fond[1]-40),0,1)[...,None]
xx=cv2.GaussianBlur((sy[...,1]-sy[...,0]>28).astype(np.float32),(0,0),1.5)[...,None]
n,lab=cv2.connectedComponents((op[...,0]>.5).astype(np.uint8));coul=np.zeros_like(sy)+255.
d=[cv2.distanceTransform((lab!=k).astype(np.uint8),cv2.DIST_L2,3) for k in range(1,n) if (lab==k).sum()>4000];ids=[k for k in range(1,n) if (lab==k).sum()>4000];print('formes',len(ids))
moy=[np.median(sy[lab==k],0) for k in ids];pr=np.argmin(np.stack(d),0)
for j,m in enumerate(moy): coul[pr==j]=vert if m[1]-m[0]>30 else (255,255,255)
t=np.zeros((H,W,3),np.float32);t[:]=(24,28,27);x,y=(W-lw)//2,(H-lh)//2
t[y:y+lh,x:x+lw]=coul*op+t[y:y+lh,x:x+lw]*(1-op)
N=24;YY,XX=np.mgrid[0:CH*S,0:CW*S].astype(np.float32);XX=XX-MG*S
for inv in (0,1):   # 1 : drapeau qui flotte vers la gauche
    tt=t[:,::-1].copy() if inv else t
    F=[];N=24
    YY,XX=np.mgrid[0:CH*S,0:CW*S].astype(np.float32);XX=XX-MG*S
    for i in range(N):
        p=2*np.pi*i/N;u=XX/W;amp=(2+6*np.clip(u,0,1))*S*np.clip(u*3,0,1)**.7
        f=2*np.pi*u*.8-p;dy=amp*.75*np.sin(f);sx=XX*(1+.012*np.sin(p)*u)
        my=YY-11*S-dy;im=cv2.remap(tt,sx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        al=((sx>=0)&(sx<W)&(my>=0)&(my<H)).astype(np.float32)
        om=1+.22*np.cos(f)*np.clip(u*3,0,1);lum=13*np.clip(np.cos(f),0,1)*np.clip(u*3,0,1)
        bord=((my<1.6*S)|(sx>W-1.6*S)).astype(np.float32)[...,None]*60
        im=np.clip(im*om[...,None]+lum[...,None]+bord,0,255)
        o=np.dstack([im*al[...,None],al*255]);o=cv2.resize(o,(CW,CH),interpolation=cv2.INTER_AREA);A=o[...,3:]/255;F.append(np.dstack([o[...,:3]/np.maximum(A,1e-3),o[...,3:]])[:,::(-1 if inv else 1)])
    g=np.vstack([np.hstack(F[i:i+8]) for i in range(0,N,8)]).clip(0,255).round().astype(np.uint8)
    Image.fromarray(g).save('/home/claude/defi-des-sommets/visuel/drapeau'+('-g' if inv else '')+'.webp',quality=90,method=6);print(g.shape)
