import numpy as np,subprocess,sys,cairocffi as C,math
SITES=[(14.8092,-61.1653,15),(16.0437,-61.6633,11),(-36.4559,148.2636,18),(-21.0989,55.4792,20),(37.751,14.9934,32),(35.3606,138.7274,32),(19.8207,-155.4681,40),(45.8326,6.8652,26),(-78.5255,-85.6171,44),(43.3499,42.4453,30),(-3.0758,37.3533,48),(63.0692,-151.007,40),(-32.6532,-70.0109,30),(27.9881,86.925,30)]
W,H,F,FPS,DUR=1480,966,2000.,30,12.2
R0=425.;H0=math.sqrt(1+(F/R0)**2)-1;CX,CY=1000.,508.
FIN={9:2300}  # largeur finale en km quand le satellite est trop flou
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
def cam(n,t):
    la1,lo1,km=SITES[n-1];la0,lo0=SITES[n-2][:2] if n>1 else (30,20)
    dl=(lo1-lo0+180)%360-180;u=ss(.5,4.9,t);p=ss(5.7,10.6,t)
    pen=.72 if abs(la1)<70 else .8;a=la0*(.72 if abs(la0)<70 else .8);la=a+(la1*pen-a)*u;q=ss(5.4,7.6,t);la=la+(la1-la1*pen)*q
    lo=lo0+dl*u-5*(1-ss(.2,1.8,t))*(1 if dl>=0 else -1)*(1 if n>1 else 0)
    hf=FIN.get(n,km*1.12)/6371/W*F;lh=math.log(H0)+(math.log(hf)-math.log(H0))*p-.035*max(0,t-8.2)
    d=1-.02*math.sin(math.pi*u)
    k=ss(5.4,8.0,t);return math.radians(la),math.radians(lo),lh-math.log(d)*-1,CX+(W/2-CX)*k,CY+(H/2-CY)*k
def vec(la,lo): la,lo=np.radians(la),np.radians(lo);return np.array([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)])
def proj(P,c):
    la,lo,lh,cx,cy=c;h=math.exp(lh);U=np.array([math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la)]);E=np.array([-math.sin(lo),math.cos(lo),0]);N=np.cross(U,E)
    P=np.atleast_2d(P);z=1+h-P@U;x=cx+F*(P@E)/z;y=cy-F*(P@N)/z;r=np.linalg.norm(P,axis=1);cachee=(P@U<1/(1+h))&(np.hypot(x-cx,y-cy)<F/math.sqrt((1+h)**2-1));return x,y,cachee
def arc(n):
    if n<2: return None
    (a,o),(b,p)=SITES[n-2][:2],SITES[n-1][:2];t=np.linspace(0,1,161);w=math.acos(np.clip(vec(a,o)@vec(b,p),-1,1));return vec(a+(b-a)*t,o+((p-o+180)%360-180)*t).T*(1+.10*min(1,w)*np.sin(np.pi*t))[:,None]
def dessin(c,n,t,k):
    ret=1-ss(6.6,8.0,t) if n!=9 else 1
    if ret<=0: return
    pts=[proj(vec(*s[:2]),k) for s in SITES]
    A=arc(n)
    if A is not None:
        x,y,h=proj(A,k);m=int(round(160*ss(.6,4.7,t)));c.set_line_cap(C.LINE_CAP_ROUND)
        for lw,al in((9,.16),(3.4,.95)):
            c.set_line_width(lw);c.set_source_rgba(.44,.74,.58,al*ret);on=False
            for i in range(m+1):
                if h[i]: on=False;continue
                (c.line_to if on else c.move_to)(x[i],y[i]);on=True
            c.stroke()
        if 0<m<160 and not h[m]: c.set_source_rgba(1,1,1,ret);c.arc(x[m],y[m],6,0,7);c.fill()
    for i in range(14):
        x,y,h=pts[i]
        if h[0]: continue
        x,y=x[0],y[0]
        if i+1==n: continue
        ok=i+1<n;c.set_source_rgba(.02,.05,.05,.75*ret);c.arc(x,y,10.5 if ok else 8.5,0,7);c.fill()
        c.set_source_rgba(*((.44,.74,.58) if ok else (.62,.68,.67)),ret);c.arc(x,y,7.5 if ok else 5.5,0,7);c.fill()
    x,y,h=pts[n-1]
    if not h[0]:
        x,y=x[0],y[0];v=ss(4.0,4.8,t) if n>1 else ss(3.4,4.4,t);v=max(v,.35)
        for d in(0,.8):
            f=((t+d)%1.6)/1.6;c.set_source_rgba(.44,.74,.58,(1-f)*.95*ret*v);c.set_line_width(4);c.arc(x,y,12+44*f,0,7);c.stroke()
        c.set_source_rgba(.02,.05,.05,.8*ret);c.arc(x,y,16,0,7);c.fill();c.set_source_rgba(1,1,1,ret);c.arc(x,y,12.5,0,7);c.fill();c.set_source_rgba(.17,.42,.31,ret);c.arc(x,y,6,0,7);c.fill()
def images(n,T,ns=4):
    la,lo,km=SITES[n-1];p=subprocess.Popen(['./globe',str(n),str(la),str(lo),str(km),str(F),str(ns)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    for t in T:
        a,b=cam(n,t),cam(n,t+.35/FPS);p.stdin.write(np.array([a,b],np.float64).tobytes());p.stdin.flush()
        im=np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3);z=np.empty((H,W,4),np.uint8);z[...,0],z[...,1],z[...,2],z[...,3]=im[...,2],im[...,1],im[...,0],255
        su=C.ImageSurface(C.FORMAT_RGB24,W,H,z,W*4);dessin(C.Context(su),n,t,cam(n,t+.17/FPS));su.flush();yield z
    p.stdin.close();p.wait()
if __name__=='__main__':
    n=int(sys.argv[1]);o=sys.argv[2]
    e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf','24','-maxrate','5M','-bufsize','8M','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-g','60',o],stdin=subprocess.PIPE)
    for z in images(n,np.arange(int(DUR*FPS))/FPS): e.stdin.write(z.tobytes())
    e.stdin.close();e.wait()
