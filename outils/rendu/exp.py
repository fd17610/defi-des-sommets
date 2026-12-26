import cv2,numpy as np,json,sys,os
from PIL import Image
W,H=2400,1350;s=int(sys.argv[1]);nuit={4,5,7,12};sol={3,6,8,10,11,13,14}
for c in (0,1,2):
  a=np.fromfile(f'o/im{s}_{c}.raw',np.uint8).reshape(H,W,4).astype(np.float32)
  if s not in nuit:
    g=np.array([0xa7,0x98,0xa6] if s in sol else [0x8b,0x98,0xae],np.float32)/255;a[...,:3]=np.clip((a[...,:3]*g-70)*1.16+68,0,255)
  Image.fromarray(a.astype(np.uint8)).save(f'out/{s}-{c}.webp',quality=80,method=4)
  e=np.fromfile(f'o/em{s}_{c}.raw',np.uint8).reshape(H,W)
  if e.max():
   e2=cv2.resize(e,(1200,675),interpolation=cv2.INTER_AREA).astype(np.float32)/255;g=cv2.GaussianBlur(e2,(0,0),5)*1.5+cv2.GaussianBlur(e2,(0,0),22)*1.6
   l=np.dstack([np.clip(e2*1.5+g*.95,0,1),np.clip(e2**1.2*.85+g*.26,0,1),np.clip(e2**3*.45+g*.04,0,1)])*255;m=l.max(2,keepdims=True);Image.fromarray(np.dstack([np.where(m>0,l/np.maximum(m,1)*255,0),m]).astype(np.uint8)).save(f'out/{s}-lave-{c}.webp',quality=85)
  p=[list(map(float,l.split())) for l in open(f'o/path{s}_{c}.txt')];p=[q for q in p if q[0]>-8];p=p[::4]+[p[-1]]
  json.dump([[round(x,4),round(y,4),round(h,1)] for x,y,h,v in p],open(f'out/p{s}-{c}.json','w'),separators=(',',':'))
  for t in('im','em'): os.remove(f'o/{t}{s}_{c}.raw')
