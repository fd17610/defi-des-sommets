import cv2,numpy as np
from PIL import Image
S={'1':'4f80afcb','2':'9f59d0d6','3':'83da58c5','4':'36345e5b','5':'ec52fccf'}
# 1 homme vert, 2 femme tresses, 3 homme barbe, 4 femme bouclee, 5 jeune homme
for k,f in S.items():
    im=np.asarray(Image.open(f'/mnt/user-data/uploads/{f}-image.webp').convert('RGB')).astype(np.float32)
    B=np.median(np.concatenate([im[:60].reshape(-1,3),im[-60:].reshape(-1,3)]),0)
    m=(np.minimum(im[...,0],im[...,2])-im[...,1])/min(B[0],B[2])
    a=1-np.clip((m-.1)/.8,0,1)
    a[a>.97]=1;a[a<.05]=0
    F=(im-(1-a[...,None])*B)/np.maximum(a[...,None],.08)
    F=np.clip(F,0,255)
    # retire la teinte magenta restante
    ex=np.clip(np.minimum(F[...,0],F[...,2])-F[...,1],0,255);e=(a<1)|(ex>10);F[...,0]-=ex*e*.95;F[...,2]-=ex*e*.95
    n,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8));
    big=np.isin(l,[i for i in range(1,n) if st[i,4]>1500]);a*=cv2.dilate(big.astype(np.uint8),np.ones((5,5)))
    o=np.dstack([np.clip(F,0,255),a*255]).astype(np.uint8)
    y,x=np.where(a>.5);print(k,im.shape,B,x.min(),x.max(),y.min(),y.max())
    # recadrage commun: pieds a 1680, echelle hauteur 1490
    s=1490/(y.max()-y.min());M=np.float32([[s,0,260-x.min()*s],[0,s,1680-y.max()*s]])
    pm=o.astype(np.float32);pm[...,:3]*=pm[...,3:]/255
    w=cv2.warpAffine(pm,M,(1376,1824),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    np.save(f'p{k}.npy',np.clip(w,0,255).astype(np.float32))
    bg=np.array([120,125,140.]);v=w[...,:3]+bg*(1-w[...,3:]/255);v=np.clip(v,0,255).astype(np.uint8).copy()
    if k in'14':
        for g in range(0,1824,100):cv2.line(v,(0,g),(1376,g),(255,255,0),1);cv2.putText(v,str(g),(2,g+28),0,.9,(255,255,0),2)
        for g in range(0,1376,100):cv2.line(v,(g,0),(g,1824),(255,255,0),1);cv2.putText(v,str(g),(g,24),0,.7,(255,255,0),2)
    Image.fromarray(v).save(f'v{k}.png')
Image.fromarray(np.hstack([np.asarray(Image.open(f'v{k}.png')) for k in '14'])).save('grille.jpg')
Image.fromarray(np.hstack([np.asarray(Image.open(f'v{k}.png').resize((688,912))) for k in '235'])).save('tous.jpg')
