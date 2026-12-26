import cv2,numpy as np
from PIL import Image
U='/mnt/user-data/uploads/';W,H=2400,1350
for f,k in(('70044a30',0),('6cdbd1bf',2),('3e985a17',1)):
    i=np.asarray(Image.open(U+f+'-image.webp').convert('RGB')).astype(np.float32);o=np.asarray(Image.open(f'/home/claude/defi-des-sommets/visuel/m/1-{k}.webp').convert('RGBA'))
    i=cv2.resize(i,(W,H),interpolation=cv2.INTER_CUBIC);B=np.median(i[:60].reshape(-1,3),0)
    m=(np.minimum(i[...,0],i[...,2])-i[...,1])/min(B[0],B[2]);a=1-np.clip((m-.1)/.75,0,1)
    n,l,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));a*=cv2.dilate((l==1+np.argmax(st[1:,4])).astype(np.uint8),np.ones((3,3)))
    sil=lambda z:np.argmax(z>.5,0).astype(np.float32)
    oa=o[...,3]/255.;so=sil(oa)
    M=np.eye(2,3,dtype=np.float32)
    try: _,M=cv2.findTransformECC(cv2.GaussianBlur(oa.astype(np.float32),(0,0),6)[::2,::2],cv2.GaussianBlur(a.astype(np.float32),(0,0),6)[::2,::2],M,cv2.MOTION_AFFINE,(3,200,1e-7),None,5);M[:,2]*=2
    except cv2.error as e: print(e)
    print(k,i.shape,B,'ecart avant',np.abs(sil(a)-so).mean().round(1),M.round(4).tolist())
    F=(i-(1-a[...,None])*B)/np.maximum(a[...,None],.1);F=np.clip(F,0,255);ex=np.clip(np.minimum(F[...,0],F[...,2])-F[...,1],0,255);z=cv2.dilate((a<.99).astype(np.uint8),np.ones((9,9)));F[...,0]-=ex*z;F[...,2]-=ex*z
    pm=np.dstack([F*a[...,None],a*255]).astype(np.float32);pm=cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);al=np.clip(pm[...,3:],0,255)
    d=np.abs(sil(al[...,0]/255)-so);print('  apres',d.mean().round(1),'max',np.percentile(d,98).round(0),'sommet x',int(np.argmin(sil(al[...,0]/255)[900:1600])+900),int(np.argmin(so[900:1600])+900))
    Image.fromarray(np.dstack([np.clip(pm[...,:3]/np.maximum(al/255,1e-2),0,255),al]).round().astype(np.uint8)).save(f'/home/claude/essai/visuel/m/1-{k}.webp',quality=84,method=6)
