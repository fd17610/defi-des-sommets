import cv2,numpy as np
from PIL import Image
l=Image.open('/home/claude/defi-des-sommets/visuel/logo.png').convert('RGBA');a=np.asarray(l).copy()
a[176:,392:]=0                       # sans la ligne "social sports club", illisible a cette taille
S=4;CW,CH=280,130;W,H=264*S,106*S
t=np.zeros((H,W,3),np.float32);t[:]=(13,20,18);t[-7*S:]=(112,188,149)
lw=int(W*.84);lh=int(lw*a.shape[0]/a.shape[1]);g=cv2.resize(a.astype(np.float32)*np.dstack([a[...,3:]/255.]*3+[np.ones_like(a[...,3:])]),(lw,lh),interpolation=cv2.INTER_AREA)
x,y=int(W*.085),int((H-7*S-lh*.86)/2);t[y:y+lh,x:x+lw]=g[...,:3]+t[y:y+lh,x:x+lw]*(1-g[...,3:]/255)
for inv in (0,1):   # 1 : drapeau qui flotte vers la gauche
    tt=t[:,::-1].copy() if inv else t
    F=[];N=24
    YY,XX=np.mgrid[0:CH*S,0:CW*S].astype(np.float32)
    for i in range(N):
        p=2*np.pi*i/N;u=XX/W;amp=(3+9*np.clip(u,0,1))*S*np.clip(u*3,0,1)**.7
        f=2*np.pi*u*1.15-p;dy=amp*.75*np.sin(f);sx=XX*(1+.012*np.sin(p)*u)
        my=YY-11*S-dy;im=cv2.remap(tt,sx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        al=((sx>=0)&(sx<W)&(my>=0)&(my<H)).astype(np.float32)
        om=1+.22*np.cos(f)*np.clip(u*3,0,1);lum=13*np.clip(np.cos(f),0,1)*np.clip(u*3,0,1)
        bord=((my<1.6*S)|(sx>W-1.6*S)).astype(np.float32)[...,None]*60
        im=np.clip(im*om[...,None]+lum[...,None]+bord,0,255)
        o=np.dstack([im*al[...,None],al*255]);o=cv2.resize(o,(CW,CH),interpolation=cv2.INTER_AREA);A=o[...,3:]/255;F.append(np.dstack([o[...,:3]/np.maximum(A,1e-3),o[...,3:]])[:,::(-1 if inv else 1)])
    g=np.vstack([np.hstack(F[i:i+8]) for i in range(0,N,8)]).clip(0,255).round().astype(np.uint8)
    Image.fromarray(g).save('/home/claude/defi-des-sommets/visuel/drapeau'+('-g' if inv else '')+'.webp',quality=90,method=6);print(g.shape)
