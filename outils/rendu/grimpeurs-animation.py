import cv2,numpy as np,sys
from PIL import Image
cv2.setNumThreads(2)
Q=.42                      # echelle de rendu (3x la taille finale)
X0,Y0,CW,CH=70,0,160,240   # cellule finale : 160x240 a .14
FW,FH=CW*3,CH*3
HIP=np.array([640.,945.]);KN=np.array([806.,1230.]);AN=np.array([872.,1525.])
def poly(p,b=2.0):
    m=np.zeros((1824,1376),np.float32);cv2.fillPoly(m,[np.int32(p)],1.);return cv2.GaussianBlur(m,(0,0),b)
def over(d,s):  d[:]=s+d*(1-s[...,3:]/255)
def rig(im,M,c0,c1,ang):   # deplace un morceau rigide : centre c0 -> c1, rotation (deg, sens trigo)
    R=cv2.getRotationMatrix2D((float(c0[0]),float(c0[1])),ang,1);R[:,2]+=np.array(c1)-np.array(c0)
    R=R*Q;R[0,2]-=X0*Q;R[1,2]-=Y0*Q
    return cv2.warpAffine(im,R,(FW,FH),flags=cv2.INTER_AREA)
def dirv(a): a=np.radians(a);return np.array([np.sin(a),np.cos(a)])
def courbe(h,k,a,n=260,r=70):  # hanche-genou-cheville, genou arrondi
    L1,L2=np.linalg.norm(k-h),np.linalg.norm(a-k);s=np.linspace(-140,L1+L2+20,n)
    p=np.where((s<L1)[:,None],h+(k-h)*(s/L1)[:,None],k+(a-k)*((s-L1)/L2)[:,None])
    f=np.stack([np.interp(np.linspace(-140,L1+L2+20,n),s,p[:,i]) for i in(0,1)],1)
    ds=s[1]-s[0];g=int(r/ds)|1;e=np.pad(f,((g,g),(0,0)),mode='reflect',reflect_type='odd');w=np.hanning(g+2)[1:-1];w/=w.sum()
    f=np.stack([np.convolve(e[:,i],w,'same')[g:-g] for i in(0,1)],1)
    t=np.gradient(f,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];return s,f,np.stack([t[:,1],-t[:,0]],1)
D=np.arange(-190,191,1.)
def bande(im):              # deroule la jambe de l'image le long de l'os
    s,f,n=courbe(HIP,KN,AN);mx=(f[:,0:1]+n[:,0:1]*D).astype(np.float32);my=(f[:,1:2]+n[:,1:2]*D).astype(np.float32)
    return cv2.remap(im,mx,my,cv2.INTER_LINEAR)
def cadre(x0,y0,w,h):
    global X0,Y0,CW,CH,FW,FH,PX,PY
    X0,Y0,CW,CH=x0,y0,w,h;FW,FH=w*3,h*3;YY,XX=np.mgrid[0:FH,0:FW].astype(np.float32);PX=(XX+.5)/Q+X0;PY=(YY+.5)/Q+Y0
YY,XX=np.mgrid[0:FH,0:FW].astype(np.float32);PX=(XX+.5)/Q+X0;PY=(YY+.5)/Q+Y0
def jambe(st,h,k,a):
    s,f,n=courbe(h,k,a);x0,x1=f[:,0].min()-150,f[:,0].max()+150
    out=np.zeros((FH,FW,4),np.float32);i0=max(0,int((x0-X0)*Q));i1=min(FW,int((x1-X0)*Q));j0=max(0,int((f[:,1].min()-60-Y0)*Q));j1=min(FH,int((f[:,1].max()+60-Y0)*Q))
    px=PX[j0:j1,i0:i1];py=PY[j0:j1,i0:i1];b=np.full(px.shape,1e9,np.float32);bi=np.zeros(px.shape,np.float32)
    for i in range(0,len(s)):
        d=(px-f[i,0])**2+(py-f[i,1])**2;q=d<b;b[q]=d[q];bi[q]=i
    ii=bi.astype(int);dx=px-f[ii,0];dy=py-f[ii,1];d=dx*n[ii,0]+dy*n[ii,1];t=dx*(-n[ii,1])+dy*n[ii,0]
    bi+=np.clip(t/(s[1]-s[0]),-.5,.5)
    out[j0:j1,i0:i1]=cv2.remap(st,(d+190).astype(np.float32),bi.astype(np.float32),cv2.INTER_LINEAR);return out
def interp(p,K):            # courbe periodique douce
    x=np.array([k[0] for k in K]);y=np.array([k[1] for k in K],float);t=np.linspace(0,1,240,endpoint=False)
    v=np.interp(t,x,y,period=1);F=np.fft.rfft(v);F[7:]=0;v=np.fft.irfft(F,240);return np.interp(p%1,t,v,period=1)
TH=[(0,31),(.12,25),(.3,8),(.45,-8),(.57,-15),(.68,6),(.8,34),(.9,42)]
SH=[(0,8),(.12,2),(.3,-7),(.45,-17),(.57,-38),(.68,-54),(.8,-30),(.9,-2)]
FT=[(0,12),(.1,1),(.4,0),(.5,-14),(.58,-38),(.68,-42),(.82,-8),(.92,12)]
L1,L2=np.linalg.norm(KN-HIP),np.linalg.norm(AN-KN)
SOL=np.array([[-30,150],[-25,120],[215,40],[190,110],[60,140]],float) # points de semelle, chaussure a plat approx (repere photo)
def semelle(a,f): r=np.radians(-(f-12));R=np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]]);return (a+SOL@R.T)
def logo_miroir(im):
    # version « vers la gauche » : le logo est inverse d'avance, il redevient lisible quand l'image est retournee
    c=np.array([477.,634.]);u=np.array([.283,-.959]);y,x=np.mgrid[0:1824,0:1376].astype(np.float32);dx,dy=x-c[0],y-c[1];a=dx*u[0]+dy*u[1];b=dx*-u[1]+dy*u[0]
    m=np.clip((138-np.abs(a))/7,0,1)*np.clip((60-np.abs(b))/7,0,1);q=cv2.remap(im,(c[0]+2*a*u[0]-dx).astype(np.float32),(c[1]+2*a*u[1]-dy).astype(np.float32),cv2.INTER_LINEAR);return (im*(1-m[...,None])+q*m[...,None]).astype(np.float32)
class P:
  def __init__(s,k,gauche=False):
    im=np.load(f'p{k}.npy');s.k=k
    if gauche: im=logo_miroir(im)
    bas=poly([(500,915),(620,945),(700,925),(770,945),(800,1000),(838,1075),(864,1150),(874,1210),(870,1290),(882,1350),(897,1430),(914,1500),(850,1545),(832,1530),(818,1480),(785,1400),(752,1290),(745,1225),(705,1180),(668,1137),(612,1072),(560,1012),(520,965)],1.5)
    hem={'4':900}.get(k,935)
    # haut du corps : tout ce qui est au dessus de l'ourlet
    haut=poly([(200,0),(1376,0),(1376,872),(870,905),(800,930),(766,958),(700,937),(640,940),(500,942),(300,942)],1.2)
    if k=='4': haut=poly([(200,0),(1376,0),(1376,872),(870,905),(800,930),(772,955),(700,914),(640,903),(500,900),(300,900)],1.2)
    s.haut=im*haut[...,None]
    # jambe : prolonge le tissu sous la veste (miroir)
    j=im*bas[...,None];h0=960 if k!='4' else 935;src=im.copy()
    for y in range(780,h0): src[y]=im[min(2*h0-y,1130)]
    top=np.zeros((1824,1376),np.float32);cv2.circle(top,(640,952),124,1,-1);top=cv2.GaussianBlur(top,(0,0),2);top[h0:]=0
    col=np.median(im[1000:1060,620:700].reshape(-1,4),0)[:3]
    r=src.copy();v=r[...,3:]/255;r[...,:3]+=col*(1-v);r[...,3]=255
    j=np.where((np.arange(1824)<h0)[:,None,None],r*top[...,None],j)
    s.st=bande(j.astype(np.float32))
    pied=im*poly([(832,1535),(850,1528),(905,1492),(935,1490),(1020,1530),(1110,1540),(1110,1700),(830,1700),(824,1560)],1.5)[...,None]
    s.pied=pied
    def loin(a):
        b=a.copy();al=b[...,3:]/255;c=b[...,:3]/np.maximum(al,1e-3)
        if k=='4' and a is s.st: # pas de bande blanche sur l'autre jambe
            l=c.max(-1);d=np.median(c[(l<60)&(al[...,0]>.9)],0);q=cv2.dilate(((l>70)&(al[...,0]>.5)).astype(np.uint8),np.ones((9,9)))[...,None];c=c*(1-q)+d*q
        b[...,:3]=c*np.array([.6,.62,.68])*al;return b
    s.st2=loin(s.st);s.pied2=loin(pied)
    # baton : morceau reel puis bas redessine
    b=im*poly([(880,866),(1000,866),(990,960),(925,1160),(885,1160),(915,960),(925,905)],1.2)[...,None]
    a=np.zeros((1824,1376),np.uint8);p0=np.array([905,1140.]);u=np.array([-.172,1.]);u/=np.linalg.norm(u);f=lambda q:tuple(int(v*16) for v in q)
    cv2.line(a,f(p0),f(p0+u*470),255,11,cv2.LINE_AA,4);cv2.line(a,f(p0+u*425),f(p0+u*438),255,30,cv2.LINE_AA,4)
    bb=np.zeros_like(b);bb[...,3]=a;bb[...,:3]=np.array([38,42,42])*(a/255.)[...,None];cv2.line(bb,f(p0+[2,0]),f(p0+u*460+[2,0]),(92,98,98,255),3,cv2.LINE_AA,4)
    bc=bb.copy();bc[1215:]=0;over(bb,b);over(bc,b);s.baton=bb;s.court=bc
    # bras leve
    arm=poly([(612,470),(650,425),(700,420),(735,455),(748,560),(752,660),(770,715),(830,752),(893,790),(900,745),(1010,740),(1010,872),(880,905),(885,866),(800,838),(700,812),(655,775),(622,700),(604,600)],2)
    s.bras=im*arm[...,None]
    m=cv2.dilate((arm>.02).astype(np.uint8),np.ones((9,9)));e=im.copy();q=.25
    sm=cv2.resize(e,None,fx=q,fy=q,interpolation=cv2.INTER_AREA);mm=(cv2.resize(m.astype(np.float32),None,fx=q,fy=q)>.05).astype(np.uint8)
    corps=np.zeros((1824,1376),np.uint8);cv2.fillPoly(corps,[np.int32([(560,440),(700,410),(780,470),(800,600),(798,720),(782,860),(768,945),(520,945),(560,700)])],1)
    lum=lambda z:np.median(z.reshape(-1,3),0)
    c1=lum(im[880:912,600:690,:3]) if k in '14' else lum(im[880:912,560:640,:3]) if k in '25' else lum(im[870:910,580:680,:3])
    lig=np.repeat(c1[None],1824,0).astype(np.float32)*(1.06 if k=='3' else 1.2)
    if k=='3': lig[600:706]=lum(im[620:690,776:792,:3])*.92
    omb=np.clip(.72+.34*(np.arange(1376)-560)/230,.7,1.0).astype(np.float32)
    ip=lig[:,None,:]*omb[None,:,None]
    mf=cv2.GaussianBlur(m.astype(np.float32),(0,0),3)[...,None];cf=cv2.GaussianBlur(corps.astype(np.float32),(0,0),2)[...,None]
    fill=np.dstack([ip,np.full((1824,1376,1),255.,np.float32)])*cf
    s.sans=(e*(1-mf)+fill*mf)*haut[...,None];s.sans[640:,862:]=0
  def corps(s,dy,dx,av,ab):
    # leger mouvement de l'avant-bras par cisaillement
    y,x=np.mgrid[0:1824,0:1376].astype(np.float32) if not hasattr(s,'g') else s.g
    s.g=(y,x);w=np.clip((x-750),0,195)*np.clip((y-650)/80,0,1);my=y+w*np.float32(np.tan(np.radians(av)))
    h=cv2.remap(s.haut,x,my,cv2.INTER_LINEAR);k=-195*np.tan(np.radians(av));return h,k
  def pose(s,tn,sn,fn,tf,sf,ff,av=0,ab=0,joie=None,pen=0):
    o=np.zeros((FH,FW,4),np.float32);P=[]
    for t,g,f in((tn,sn,fn),(tf,sf,ff)):
        k=HIP+dirv(t)*L1;a=k+dirv(g)*L2;P.append((k,a,semelle(a,f)[:,1].max()))
    dy=1672-max(P[0][2],P[1][2]) if joie is None else 1672-max(P[0][2],P[1][2])-joie[1]
    v=np.array([0,dy]);h=HIP+v
    for (k,a,_),f,st,pi in((P[1],ff,s.st2,s.pied2),(P[0],fn,s.st,s.pied)):
        over(o,rig(pi,None,AN,a+v,f-12));over(o,jambe(st,h,k+v,a+v))
    if joie is None:
        c,kk=s.corps(dy,0,av,ab);over(o,rig(c,None,HIP,h,-pen));over(o,rig(s.baton,None,(945,810),(945,810+kk)+v,ab))
    else:
        th=joie[0];over(o,rig(s.sans,None,HIP,h,0))
        c0=np.array([675.,520.]);r=np.radians(-th);d=np.array([270.,290.]);R=np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]])
        main=c0+R@d+v;over(o,rig(s.court,None,(945,810),main,th+joie[2]));over(o,rig(s.bras,None,c0,c0+v,th))
    return o,dy
def reduit(o): return cv2.resize(o,(CW,CH),interpolation=cv2.INTER_AREA)
def marche(p,q):
    A=[interp(q+d,K) for d in(0,.5) for K in(TH,SH,FT)]
    return p.pose(*A,av=5*np.sin(2*np.pi*(q+.05)),ab=9*np.sin(2*np.pi*(q-.05)))
def joie(p,q):
    b=abs(np.sin(np.pi*q))**1.2;f=(1-b)*8
    return p.pose(8+f,-2-f,0,-7+f,-12-f,-2,joie=(84+7*np.sin(2*np.pi*q),b*34,78+7*np.sin(2*np.pi*q)))
if __name__=='__main__':
    ex=[]
    for k,G in [(k,g) for k in '12345' for g in(0,1)]:
        p=P(k,G);cadre(70,0,160,240);W=[reduit(marche(p,i/32)[0]) for i in range(32)]
        cadre(70,-430,208,300);J=[reduit(joie(p,i/16)[0]) for i in range(16)]
        for n,L in(('m',W),('j',J)):
            g=np.vstack([np.hstack(L[i:i+8]) for i in range(0,len(L),8)]);al=g[...,3:]/255;g=np.dstack([np.clip(g[...,:3]/np.maximum(al,1e-3),0,255),g[...,3:]])
            Image.fromarray(g.round().astype(np.uint8)).save(f'/home/claude/defi-des-sommets/visuel/g{k}{n}{"g" if G else ""}.webp',quality=86,method=6)
        bg=np.array([110,118,130.]);v=lambda l:np.clip(l[...,:3]+bg*(1-l[...,3:]/255),0,255)
        ex.append(np.hstack([np.pad(v(W[i]),((60,0),(0,0),(0,0)),constant_values=110) for i in(0,5,10,16,21,27)]+[v(J[i]) for i in(0,4,8)]))
    Image.fromarray(np.vstack(ex).astype(np.uint8)).resize((1584*1,1500)).save('essai.png')
