import numpy as np,cv2
from scipy.ndimage import median_filter
for o in range(1,15):
  a=np.fromfile(f'data/{o}.f32',np.float32).reshape(1000,1000)
  if o in(1,2):
    m=median_filter(a,17);d=np.abs(a-m)>(70 if o==1 else 90);d=cv2.dilate(d.astype(np.uint8),np.ones((7,7)));cy,cx=np.mgrid[:1000,:1000];d[np.hypot(cx-500,cy-500)<45]=0;print(o,'points corriges',int(d.sum()));w=cv2.GaussianBlur(d.astype(np.float32),(0,0),2);a=a*(1-w)+m*w
  if o==4: a=cv2.medianBlur(a,3)
  cv2.resize(cv2.GaussianBlur(a.astype(np.float32),(0,0),1.0),(2000,2000),interpolation=cv2.INTER_CUBIC).tofile(f'data/{o}.h2')
