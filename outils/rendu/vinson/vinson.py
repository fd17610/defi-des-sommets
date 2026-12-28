# Vinson sculpte : x = droite de l'ecran, z = vers le fond, camera cote z negatif. Altitudes en metres.
import numpy as np,cv2
N=2000;KM=15000/2.   # metres par unite
r=np.random.default_rng(9)
z,x=np.mgrid[1:-1:N*1j,-1:1:N*1j].astype(np.float32)
def bruit(f,o=5,g=.5,cr=False,X=None,Y=None):
    X=x if X is None else X;Y=z if Y is None else Y;s=np.zeros((N,N),np.float32);a=1.;t=0;p=1.
    for k in range(o):
        n=int(64);G=r.random((n,n)).astype(np.float32);u=np.mod(X*f+17.3*k+3,n).astype(np.float32);v=np.mod(Y*f+9.1*k+5,n).astype(np.float32)
        q=cv2.remap(np.pad(G,((0,2),(0,2)),'wrap'),u,v,cv2.INTER_CUBIC)
        if cr:q=(1-np.abs(2*q-1).clip(0,1))**2*p;p=np.clip(q*1.5,0,1)
        s+=a*q;t+=a;a*=g;f*=2.03
    return s/t
wx=x+.035*(bruit(5,4)-.5)+.012*(bruit(18,3)-.5);wz=z+.035*(bruit(5,4)-.5)+.012*(bruit(18,3)-.5)
fin=bruit(30,4,cr=True)-.4
def arete(P,pente,creux=.55,cannel=150,freq=26,dents=70):
    """ligne de crete : hauteur qui descend de part et d'autre, cannelures dans le sens de la pente"""
    B=np.full((N,N),1e9,np.float32);H=np.zeros((N,N),np.float32);T=np.zeros((N,N),np.float32);L=0;D=np.zeros((N,N),np.float32);F=np.full((N,N),-1e9,np.float32)
    for (x0,z0,h0),(x1,z1,h1) in zip(P,P[1:]):
        dx,dz=x1-x0,z1-z0;l=np.hypot(dx,dz);t=np.clip(((wx-x0)*dx+(wz-z0)*dz)/l**2,0,1);d=np.hypot(wx-x0-t*dx,wz-z0-t*dz);h=h0+(h1-h0)*t
        f=h-pente*KM*d;m=f>F;F[m]=f[m];D[m]=d[m];T[m]=(L+t*l)[m];H[m]=h[m];L+=l
    q=np.abs(np.interp(T*freq,np.arange(400),r.random(400)).astype(np.float32)*2-1);q2=np.abs(np.interp(T*freq*2.7+50,np.arange(1200),r.random(1200)).astype(np.float32)*2-1)
    dm=D*KM;chute=pente*KM*D;chute=chute*(1-creux*.55*np.clip(chute/1600,0,1))   # versant concave
    ma=np.clip(dm/260,0,1)*np.clip(1.9-dm/900,0,1)
    return H-chute-ma*cannel*(q*.8+q2*.4)+dents*np.clip(1-dm/300,0,1)*(fin)
sm=lambda a,b,k:np.logaddexp(a/k,b/k)*k
# glacier : grand plateau, puis chute de seracs, puis glacier du bas
zz=wz+.05*np.sin(x*3.1+.6)+.02*np.sin(x*7)
g=np.interp(zz,[-1,-.86,-.70,-.60,-.50,-.38,-.24,-.10,.3,1],[1950,2080,2230,2420,2700,2960,3200,3420,3700,3400]).astype(np.float32)
g=cv2.GaussianBlur(g,(0,0),14)+70*(bruit(4,3)-.5)+16*(bruit(20,3)-.5)
casse=.7*np.exp(-((zz+.50)/.05)**2)+.5*np.exp(-((zz+.30)/.04)**2);g+=casse*55*(bruit(38,3,cr=True)-.4)
A=[
 ([(0,0,4892),(-.09,-.02,4640),(-.20,-.05,4330),(-.31,-.09,4080),(-.40,-.13,4150),(-.47,-.15,3980),(-.62,-.12,3700),(-.85,-.02,3850),(-1.1,.05,3700)],.92),
 ([(0,0,4892),(.06,.02,4680),(.12,.015,4600),(.19,-.02,4760),(.27,-.03,4790),(.36,-.02,4680),(.47,.02,4420),(.62,.05,4300),(.80,.04,4080),(1.1,.1,3900)],1.0),
 ([(0,0,4892),(-.02,-.09,4330),(-.06,-.18,3760),(-.09,-.27,3330)],1.05),
 ([(-.20,-.05,4330),(-.22,-.14,3820),(-.25,-.23,3380)],1.05),
 ([(.19,-.02,4760),(.17,-.11,4250),(.155,-.20,3720),(.15,-.27,3350)],1.1),
 ([(.31,-.03,4760),(.33,-.12,4260),(.36,-.22,3680),(.38,-.30,3250)],1.1),
 ([(.47,.02,4420),(.51,-.08,4020),(.56,-.19,3520),(.60,-.27,3150)],1.0),
 ([(.70,.04,4200),(.76,-.10,3800),(.80,-.22,3300)],1.0),
 ([(-.40,-.13,4150),(-.47,-.22,3760),(-.52,-.32,3240)],1.0),
 # eperons du bas : ils encadrent le glacier par ou passe la montee
 ([(-1.1,-.22,3900),(-.86,-.30,3700),(-.66,-.38,3420),(-.50,-.46,3080),(-.38,-.52,2760),(-.30,-.57,2480)],.95),
 ([(-.66,-.38,3420),(-.66,-.50,2900),(-.64,-.60,2420)],.95),([(-.86,-.30,3700),(-.90,-.46,3100),(-.92,-.62,2400)],.95),
 ([(1.1,-.20,3900),(.90,-.30,3650),(.74,-.38,3340),(.62,-.46,2980),(.53,-.53,2640),(.47,-.58,2420)],.95),
 ([(.74,-.38,3340),(.77,-.50,2820),(.78,-.60,2380)],.95),
 # sommets voisins au fond
 ([(-1.1,.46,4150),(-.86,.42,4430),(-.74,.40,4720),(-.64,.41,4400),(-.52,.38,4180),(-.38,.36,3950)],.95),
 ([(-.74,.40,4720),(-.70,.28,4060)],1.0),([(.55,.52,4150),(.74,.48,4480),(.90,.50,4230),(1.1,.5,4300)],.95),
]
h=g.copy()
for P,p in A: h=sm(h,arete(P,p),26)
h+=22*(bruit(60,3)-.5)*np.clip((h-g)/200,0,1)
b=np.clip((np.maximum(np.abs(x),z)-.86)/.12,0,1);b=b*b*(3-2*b);h=h*(1-b)+(2900+.25*(g-2900))*b
i=np.unravel_index(h.argmax(),h.shape);print('sommet',x[i],z[i],h.max(),'bas',h.min())
h=np.where(h>4700,h*1.0,h);h+=(4892-h.max())
h.astype(np.float32).tofile('v9/data/9.h2');np.zeros((N,N,3),np.uint8).tofile('v9/data/9.sat')
