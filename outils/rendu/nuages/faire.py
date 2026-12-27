import subprocess,numpy as np,cv2,sys,time
A={'banc':(0,2400,480,3),'haut':(1,2400,400,12),'voile':(2,1800,360,5)};q=float(sys.argv[1]) if len(sys.argv)>1 else 1;L=[]
for n,(t,w,h,s) in A.items():
    w,h=int(w*q),int(h*q);t0=time.time();o=np.frombuffer(subprocess.run(['./nuages',str(t),str(w),str(h),str(s)],capture_output=True).stdout,np.float32).reshape(h,w,2);l=np.clip(o[...,0],0,1.15)/1.15;a=o[...,1].copy()
    y=np.linspace(0,1,h)[:,None];a*=np.clip(y/.06,0,1)
    if t: a*=np.clip((1-y)/.12,0,1)
    np.save(n+'.npy',np.dstack([l,a]));print(n,time.time()-t0,l[a>.5].min() if (a>.5).any() else 0,l.max(),a.mean());c=(np.array([140,105,70])*(1-a[...,None])+a[...,None]*l[...,None]*255).clip(0,255).astype(np.uint8);L.append(cv2.resize(c,(1600,int(h*1600/w))))
cv2.imwrite('x.jpg',np.vstack(L))
