# Couches du globe : Terre de la NASA (jour, nuit, nuages, relief), cotes Natural Earth, satellite et relief des sommets
import numpy as np,cv2,json,cairocffi as C
T='npm/three-globe-2.45.7/package/example/';J=json.load(open('npm/world-atlas-2.0.2/package/land-10m.json'))
SITES=[(14.8092,-61.1653,15,1),(16.0437,-61.6633,11,2),(-36.4559,148.2636,18,3),(-21.0989,55.4792,20,15),(37.751,14.9934,32,5),(35.3606,138.7274,32,6),(19.8207,-155.4681,40,7),(45.8326,6.8652,26,8),(-78.5255,-85.6171,44,9),(43.3499,42.4453,30,10),(-3.0758,37.3533,48,11),(63.0692,-151.007,40,12),(-32.6532,-70.0109,30,13),(27.9881,86.925,30,14)]
s,t=J['transform']['scale'],J['transform']['translate'];A=[np.cumsum(np.array(a),0)*s+t for a in J['arcs']]
def anneau(r):
    L=[]
    for i in r: a=A[i] if i>=0 else A[~i][::-1];L.append(a if not L else a[1:])
    return np.vstack(L)
P=[]
for g in J['objects']['land']['geometries']:
    for p in ([g['arcs']] if g['type']=='Polygon' else g['arcs']): P.append([anneau(r) for r in p])
print(len(P),'terres')
def raster(n,m,proj):
    su=C.ImageSurface(C.FORMAT_A8,n,m);c=C.Context(su);c.set_fill_rule(C.FILL_RULE_EVEN_ODD)
    for p in P:
        Q=[proj(r) for r in p]
        if any(q is None for q in Q[:1]): continue
        for q in Q:
            if q is None: continue
            c.move_to(*q[0]);[c.line_to(*z) for z in q[1:]];c.close_path()
        c.fill()
    su.flush();return np.frombuffer(su.get_data(),np.uint8).reshape(m,su.get_stride())[:,:n].copy()
W,H=8192,4096
def tour(d):
    def f(r):
        x=np.unwrap(r[:,0],period=360);y=r[:,1]
        if abs(x[-1]-x[0])>180: x=np.r_[x,x[-1],x[0]];y=np.r_[y,-90,-90]
        x=x+d
        return None if x.max()<-180 or x.min()>180 else np.c_[(x+180)/360*W,(90-y)/180*H]
    return f
gm=np.maximum.reduce([raster(W,H,tour(d)) for d in(-360,0,360)]);gm.tofile('c/masque.raw')
R=lambda f:cv2.imread(T+f)[:,:,::-1]
j=R('img/earth-blue-marble.jpg').astype(np.float32)/255;m4=cv2.resize(gm,(4096,2048),interpolation=cv2.INTER_AREA).astype(np.float32)/255
# couleur de terre debordee sous la mer, pour des cotes nettes
sur=cv2.erode((m4>.97).astype(np.float32),np.ones((3,3)));o=j*sur[...,None];w=sur.copy()
for k in(1.2,3,8,20):
    a=cv2.GaussianBlur(j*sur[...,None],(0,0),k);b=cv2.GaussianBlur(sur,(0,0),k);q=np.clip(1-w,0,1)*np.clip(b*30,0,1);o+=q[...,None]*a/np.maximum(b,1e-4)[...,None];w=np.clip(w+q,0,1)
df=np.tile(np.array([.17,.22,.13],np.float32),(2048,1,1));df[1024+int(62/180*2048):]=(.72,.75,.78);o+=np.clip(1-w,0,1)[...,None]*df
def grade(c):
    c=np.clip(c,0,1);l=(c@np.array([.3,.59,.11],np.float32))[...,None];c=l+(c-l)*.8;c=c**.86*np.array([.80,.92,1.0],np.float32);return np.clip(c,0,1)
(grade(o)*255).astype(np.uint8).tofile('c/terre.raw')
n=R('img/earth-night.jpg').astype(np.float32);l=np.clip((n[...,0]*.7+n[...,1]*.5-n[...,2]*.35-22)/150,0,1);(l**.9*255).astype(np.uint8).tofile('c/nuit.raw')
cv2.imread(T+'clouds/clouds.png',-1)[...,3].tofile('c/nuages.raw')
cv2.resize(cv2.imread(T+'img/earth-topology.png',0),(4096,2048),interpolation=cv2.INTER_CUBIC).tofile('c/topo.raw')
def xyz(lo,la): lo,la=np.radians(lo),np.radians(la);return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
for i,(la,lo,km,d) in enumerate(SITES):
    U=xyz(np.array([lo]),np.array([la]))[0];a=np.radians(lo);E=np.array([-np.sin(a),np.cos(a),0]);N=np.cross(U,E)
    for nom,dm in(('A',900),('B',100)):
        e=dm/6371.
        def pr(r):
            p=xyz(r[:,0],r[:,1]);u=p@U
            if u.max()<.7: return None
            x,y=p@E,p@N;h=np.hypot(x,y)+1e-9;f=np.where(u<.5,3/h,1);x,y=x*f,y*f
            if np.abs(x).min()>e and (x.max()<0 or x.min()>0) or np.abs(y).min()>e and (y.max()<0 or y.min()>0): return None
            return np.c_[(x/e+1)*2048,(1-y/e)*2048]
        raster(4096,4096,pr).tofile(f'c/{i+1}{nom}.raw')
    S=np.fromfile(f'/home/claude/reel/data/{d}.sat',np.uint8).reshape(2000,2000,3).astype(np.float32)/255;Z=np.fromfile(f'/home/claude/reel/data/{d}.h2',np.float32).reshape(2000,2000)
    if d==9: Z=cv2.GaussianBlur(Z,(0,0),26);S=cv2.GaussianBlur(S,(0,0),40)
    pas=km*1000/2000;gy,gx=np.gradient(cv2.GaussianBlur(Z,(0,0),1.5),pas);nz=1/np.sqrt(1+(1.5*gx)**2+(1.5*gy)**2);om=np.clip((1.5*gx*.55+1.5*gy*.45+.7)*nz/.7,.18,1.75)
    if d==15:  # nuages de la photo satellite : on remet la couleur du terrain autour
        q=cv2.dilate(((S.min(2)>.36)&(S.max(2)-S.min(2)<.22)).astype(np.uint8),np.ones((9,9))).astype(np.float32);b=1-q;f=np.zeros_like(S);v=np.zeros_like(b)
        for k in(8,30,120): a=cv2.GaussianBlur(S*b[...,None],(0,0),k);z=cv2.GaussianBlur(b,(0,0),k);e=(1-v)*np.clip(z*4,0,1);f+=e[...,None]*a/np.maximum(z,1e-3)[...,None];v+=e
        q=cv2.GaussianBlur(q,(0,0),5)[...,None];S=S*(1-q)+f*q
    ga=np.clip(.25/(grade(S)*om[...,None]).mean(),.9,1.75);S=np.clip(S*ga**1.1,0,1.15) if ga>1 else S;print('gain',round(float(ga),2))
    c=grade(S)*om[...,None]
    ref=j[int((90-la)/180*2048)%2048,int((lo+180)/360*4096)%4096];print(i+1,'sat',S.mean((0,1)).round(2),'nasa',ref.round(2),'zmax',Z.max())
    (np.clip(c,0,1)*255).astype(np.uint8).tofile(f'c/{i+1}S.raw')
    ks=int(round(km/200*4096));B=np.fromfile(f'c/{i+1}B.raw',np.uint8).reshape(4096,4096)[2048-ks//2:2048+ks//2,2048-ks//2:2048+ks//2];te=cv2.GaussianBlur(cv2.erode((cv2.resize(B,(2000,2000))>200).astype(np.uint8),np.ones((61,61))).astype(np.float32),(0,0),14)[...,None]
    g=grade(S);w1=te[...,0]+1e-3;c2=cv2.GaussianBlur(cv2.resize(g*te,(200,200),interpolation=cv2.INTER_AREA),(0,0),16)/cv2.GaussianBlur(cv2.resize(w1,(200,200),interpolation=cv2.INTER_AREA),(0,0),16)[...,None]*.92;c2=cv2.resize(c2,(2000,2000));(np.clip(c2,0,1)*255).astype(np.uint8).tofile(f'c/{i+1}M.raw')
    if i in(0,8,11): cv2.imwrite(f's{i+1}.jpg',np.hstack([cv2.resize(np.fromfile(f'c/{i+1}{k}.raw',np.uint8).reshape(4096,4096),(600,600),interpolation=cv2.INTER_AREA)[...,None].repeat(3,2) for k in 'AB']+[cv2.resize((np.clip(c,0,1)*255).astype(np.uint8),(600,600),interpolation=cv2.INTER_AREA)[:,:,::-1]]))
r=np.random.default_rng(4);b=np.zeros((1024,1024),np.float32)
for k in range(2,9):
    q=2**k;z=r.random((q,q),np.float32);z=np.pad(z,2,mode='wrap');z=cv2.resize(z,None,fx=1024/q,fy=1024/q,interpolation=cv2.INTER_CUBIC);d=2*1024//q;b+=z[d:d+1024,d:d+1024]*.58**(k-2)
b=(b-b.min())/(b.max()-b.min());b.astype(np.float32).tofile('c/bruit.raw')
