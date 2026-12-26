# vignettes de la vue « 14 sommets », tirées des vues d'ensemble. A relancer apres chaque nouvelle montagne.
import cv2,numpy as np,json
from PIL import Image
ALT=[1397,1467,2228,2632,3400,3776,4207,4806,4892,5642,5895,6190,6961,8849]
P=json.loads(open('visuel/sentiers.js').read().split('var SENTIERS=')[1].split(';')[0])
for n,alt in enumerate(ALT,1):
    a=np.asarray(Image.open(f'visuel/m/{n}-0.webp').convert('RGBA')).astype(np.float32);H,W=a.shape[:2]
    xs,ys=P[f'{n}-0'][-1][:2];xs=int(xs*W);top=np.argmax(a[...,3]>128,0);z=slice(max(0,xs-110),xs+110);xs=z.start+int(np.argmin(top[z]));ys=int(top[xs])
    h=78+alt*.0585;base={3:.98,9:.98}.get(n,.94)*H;e=h/(base-ys)                 # echelle ecran
    dl=(95+h*.46)/e                                                              # demi largeur
    x0,x1=int(xs-dl),int(xs+dl);c=np.zeros((int(base)-ys+6,x1-x0,4),np.float32);sx0,sx1=max(0,x0),min(W,x1);src=a[max(0,ys-6):int(base),sx0:sx1];c[-src.shape[0]:,sx0-x0:sx1-x0]=src
    hh,ww=c.shape[:2];u=np.abs((np.arange(ww)-ww/2)/(ww/2));f=np.clip((1-u)/.42,0,1);f=f*f*(3-2*f)
    if sx0>x0: g=np.clip((np.arange(ww)-(sx0-x0))/(ww*.25),0,1);f*=g*g*(3-2*g)
    if sx1<x1: g=np.clip(((sx1-x0)-np.arange(ww))/(ww*.25),0,1);f*=g*g*(3-2*g)
    c[...,3]*=f[None];c[...,:3]*=c[...,3:]/255;k=e*1.3;o=cv2.resize(c,(round(ww*k),round(hh*k)),interpolation=cv2.INTER_AREA);o[...,:3]=np.clip(o[...,:3]/np.maximum(o[...,3:]/255,1e-3),0,255)
    Image.fromarray(o.round().astype(np.uint8)).save(f'visuel/f/{n}.webp',quality=82,method=6);print(n,o.shape,round(h))
