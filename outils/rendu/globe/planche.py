import sys,cv2,numpy as np,film,time
T=[float(x) for x in sys.argv[2].split(',')];L=[]
for n in map(int,sys.argv[1].split(',')):
    t0=time.time();L.append(np.hstack([cv2.resize(z[...,:3],(740,483),interpolation=cv2.INTER_AREA) for z in film.images(n,T)]));print(n,(time.time()-t0)/len(T),'s/image')
cv2.imwrite('x.jpg',np.vstack(L),[1,90])
