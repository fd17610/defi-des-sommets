# pose des images generees sur le vrai contour. usage : poser.py numero dossier
import cv2,numpy as np,sys,os,glob,itertools
from PIL import Image
CHAUD={12:-.35,8:.3,9:-.25,10:-.4,11:0}   # 1 = versants rechauffes, negatif = image recue trop jaune, on la refroidit
W,H=2400,1350;SRC='/home/claude/defi/pack/';OUT=sys.argv[3]
sil=lambda z:np.argmax(np.vstack([z>.5,np.ones((1,z.shape[1]),bool)]),0).astype(np.float32)
def cle(f):
    i=np.asarray(Image.open(f).convert('RGB')).astype(np.float32);d=i.shape;i=cv2.resize(i,(W,H),interpolation=cv2.INTER_CUBIC)
    B=np.median(i[:50].reshape(-1,3),0);m=(np.minimum(i[...,0],i[...,2])-i[...,1])/max(60,min(B[0],B[2])-B[1]);a=1-np.clip((m-.1)/.75,0,1)
    if '/ancien5/1.' in f: z=np.arange(W)<660;a[:,z]=np.minimum(a,1-np.clip((m-.0)/.07,0,1))[:,z]   # bavure rose de l'image de l'Etna
    n,l,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));a*=cv2.dilate((l==1+np.argmax(st[1:,4])).astype(np.uint8),np.ones((3,3)))
    # trous roses a l'interieur : garder plein
    s=sil(a);a[(np.arange(H)[:,None]>s[None]+25)&(m<.6)]=1 ;return i,a,B,d
n=int(sys.argv[1]);F=sorted(f for f in glob.glob(sys.argv[2]+'/*') if f.lower().endswith(('.png','.jpg','.jpeg','.webp')))
O={k:np.asarray(Image.open(f'/home/claude/defi/relief-ref/{n}-{k}.webp').convert('RGBA'))[...,3]/255. for k in(0,1,2)}
C=[cle(f) for f in F];E=np.array([[np.abs(sil(c[1])-sil(O[k])).mean() for k in(0,1,2)] for c in C])
P=min(itertools.permutations(range(3),len(F)),key=lambda p:sum(E[i,k] for i,k in enumerate(p)))
for (i,a,B,d),f,k,e in zip(C,F,P,E):
    M=np.eye(2,3,dtype=np.float32);o=O[k]
    try: _,M=cv2.findTransformECC(cv2.GaussianBlur(o.astype(np.float32),(0,0),8)[::2,::2],cv2.GaussianBlur(a.astype(np.float32),(0,0),8)[::2,::2],M,cv2.MOTION_AFFINE,(3,300,1e-7),None,5);M[:,2]*=2
    except cv2.error: print('  recalage impossible')
    R=(i-(1-a[...,None])*B)/np.maximum(a[...,None],.1);R=np.clip(R,0,255);ex=np.clip(np.minimum(R[...,0],R[...,2])-R[...,1],0,255);z=cv2.dilate((a<.99).astype(np.uint8),np.ones((13,13)));R[...,0]-=ex*z;R[...,2]-=ex*z
    if n==14 and k==0:   # tache violette de la brume, bord gauche : reprise des couleurs voisines
        t=(ex[500:760,:260]>14)&(a[500:760,:260]>.05);t=cv2.dilate(t.astype(np.uint8),np.ones((25,25))).astype(np.float32);q=R[500:760,:260].astype(np.float32);t[178:]=0;w=(1-t)*(a[500:760,:260]>.97);A=np.dstack([cv2.GaussianBlur(q[...,j]*w,(0,0),16) for j in(0,1,2)])/np.maximum(cv2.GaussianBlur(w.astype(np.float32),(0,0),16),1e-4)[...,None]
        t=cv2.GaussianBlur(t,(0,0),5)[...,None];R[500:760,:260]=q*(1-t)+np.clip(A,0,255)*t;a[500:760,:260]=np.where(t[...,0]>.5,np.clip(a[500:760,:260]*1.0,0,1),a[500:760,:260])
    pm=np.dstack([R*a[...,None],a*255]).astype(np.float32);pm=np.clip(cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT),0,255);al=pm[...,3:]
    dd=np.abs(sil(al[...,0]/255)-sil(o));print(n,os.path.basename(f)[:40],d[:2],'-> vue',k,'ecart brut',e[k].round(1),'apres',dd.mean().round(1),'p98',np.percentile(dd,98).round(0),'fond',B)
    c=np.clip(pm[...,:3]/np.maximum(al/255,1e-2),0,255);l=c@np.array([.3,.59,.11],np.float32);b=np.clip((c[...,2]-c[...,0])/60,0,1)[...,None]   # lumiere de cinema : or garde, ombres bleues calmees
    if n>=8:   # neige : ombres bleues gardees, versants au soleil rechauffes
        v=np.clip((l-70)/110,0,1)[...,None]*(1-b);v*=CHAUD.get(n,1);c=l[...,None]+(c-l[...,None])*((1.05 if CHAUD.get(n,1)>0 else .8)-.35*b*(CHAUD.get(n,1)>0));c*=1+v*np.array([.07,.0,-.17])
    else: c=l[...,None]+(c-l[...,None])*(.92-.5*b);c*=np.array([.98,.99,1.04])
    Image.fromarray(np.dstack([np.clip(c,0,255),al]).round().astype(np.uint8)).save(f'{OUT}/{n}-{k}.webp',quality=84,method=6)
