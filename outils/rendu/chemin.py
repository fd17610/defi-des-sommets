# retrace un sentier a partir de points poses sur l'image d'ensemble, sans toucher aux cameras ni aux photos
# usage : chemin.py numero  (points dans C) -> o/pathN_k.txt, puis visuel/sentiers.js
import subprocess,sys,json,numpy as np,cv2
from PIL import Image
C={10:[(.055,.925),(.10,.885),(.16,.867),(.225,.853),(.285,.835),(.318,.795),(.29,.762),(.288,.728),(.335,.712),(.385,.70),(.435,.672),(.495,.678),(.55,.682),(.592,.655),(.598,.612),(.56,.578),(.50,.562),(.443,.543),(.428,.50),(.465,.457),(.52,.432),(.578,.42),(.603,.388),(.592,.35),(.574,.322)]}
n=int(sys.argv[1]);wp=C[n];s=open('/home/claude/reel/r3.c').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r('sprintf(fn,"o/path%d_%d.txt",S,c);','if(c==0)nouveau();static float G0[4000][2];memcpy(G0,P,sizeof P);int n0=np;if(nN){memcpy(P,PN,sizeof P);np=nN;}sprintf(fn,"o/path%d_%d.txt",S,c);')
i=s.index('sprintf(fn,"o/path%d_%d.txt",S,c);');j=s.index('fclose(f);',i)+10;s=s[:j]+'memcpy(P,G0,sizeof P);np=n0;'+s[j:]
r(' V dc=dirA(Z.az);',' sommetN=top; V dc=dirA(Z.az);')
m=s.index('int main(');k=len(wp)
s=s[:m]+"""static float PN[4000][2];static int nN=0;static V sommetN;
static void nouveau(void){static float Q[][2]={"""+','.join('{%gf,%gf}'%w for w in wp)+""",{0,0}};int k=sizeof Q/sizeof Q[0];proj(sommetN,&Q[k-1][0],&Q[k-1][1]);static float T_[4000][2];int m=0;
 for(int i=0;i<k-1;i++)for(int q=0;q<8;q++){float t=q/8.f,X[2];for(int c=0;c<2;c++){float a=Q[i?i-1:0][c],b=Q[i][c],e=Q[i+1][c],f=Q[i+2<k?i+2:k-1][c];X[c]=b+.5f*t*((e-a)+t*((2*a-5*b+4*e-f)+t*(3*(b-e)+f-a)));}
  V d=nrm(add(F,add(mul(R_,(X[0]-.5f)*W/HH/foc),mul(U,(.5f-X[1])/foc))));float h=hit(O,d,9);if(h<0){printf("ciel %.3f %.3f\\n",X[0],X[1]);continue;}V p=add(O,mul(d,h));T_[m][0]=p.x;T_[m][1]=p.z;m++;}
 T_[m][0]=sommetN.x;T_[m][1]=sommetN.z;m++;for(int i=0;i<m;i++){PN[m-1-i][0]=T_[i][0];PN[m-1-i][1]=T_[i][1];}nN=m;}
"""+s[m:]
# un seul point par segment : entre deux points, le relief peut passer dans un creux cache
a=s.index('if(c==0)nouveau()');s=s[:a]+s[a:].replace('for(int k=0;k<4;k++){float t=k/4.f','for(int k=0;k<1;k++){float t=k/4.f',1)
open('r.c','w').write(s);subprocess.run('gcc -O3 -march=native -ffast-math -fopenmp r.c -o r -lm',shell=True,check=True,stderr=subprocess.DEVNULL);print(subprocess.run(['./r',str(n),'480','270','1'],capture_output=True,text=True).stdout)
V='/home/claude/defi-des-sommets/visuel/'
P=[np.array([list(map(float,l.split())) for l in open(f'o/path{n}_{c}.txt')]) for c in(0,1,2)]
R=[]
for c in(0,2,1):
    a=np.asarray(Image.open(f'{V}m/{n}-{c}.webp').convert('RGBA'));im=a[...,2::-1].copy();im[a[...,3]<128]=(120,80,50);L=[(int(x*2400),int(y*1350)) for x,y,h,v in P[c] if -1<x<2 and -1<y<2]
    for p,q in zip(L,L[1:]): cv2.line(im,p,q,(130,200,110),10,cv2.LINE_AA)
    R.append(cv2.resize(im,(1400,788) if c==0 else (700,394),interpolation=cv2.INTER_AREA))
cv2.imwrite('/home/claude/defi/x.jpg',np.vstack([R[0],np.hstack(R[1:])]),[1,90])
if len(sys.argv)>2:
    F=V+'sentiers.js';S=open(F).read();i=S.index('var SENTIERS=')+13;J,q=json.JSONDecoder().raw_decode(S[i:]);h=P[0][:,2];top=J[f'{n}-0'][-1][2]
    d=np.maximum(np.diff(h),0);l=np.hypot(np.diff(P[0][:,0])*2400,np.diff(P[0][:,1])*1350);a=h[0]+(top-h[0])*np.r_[0,np.cumsum(.3*d/d.sum()+.7*l/l.sum())]
    for c in(0,1,2): J[f'{n}-{c}']=[[round(float(p[0]),4),round(float(p[1]),4),round(float(z),1)] for p,z in zip(P[c],a) if p[0]>-8]
    open(F,'w').write(S[:i]+json.dumps(J,separators=(',',':'))+S[i+q:]);print('installe',len(h),h[0],top)
