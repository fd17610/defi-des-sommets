// bancs de nuages en volume, raccord parfait gauche-droite. sortie : flottants (lumiere, alpha). usage : nuages type W H graine > fichier
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static int PX;static unsigned SD;
static inline float hs(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u+SD*1274126177u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777215.f;}
static inline float vn(float x,float y,float z,int per){int i=floorf(x),j=floorf(y),k=floorf(z);float a=x-i,b=y-j,c=z-k;a=a*a*a*(a*(a*6-15)+10);b=b*b*b*(b*(b*6-15)+10);c=c*c*c*(c*(c*6-15)+10);int i0=((i%per)+per)%per,i1=(i0+1)%per;
 #define L(A,B,t) ((A)+((B)-(A))*(t))
 return L(L(L(hs(i0,j,k),hs(i1,j,k),a),L(hs(i0,j+1,k),hs(i1,j+1,k),a),b),L(L(hs(i0,j,k+1),hs(i1,j,k+1),a),L(hs(i0,j+1,k+1),hs(i1,j+1,k+1),a),b),c);}
// bruit cellulaire pour les bourrelets
static inline float wo(float x,float y,float z,int per){int i=floorf(x),j=floorf(y),k=floorf(z);float m=9;for(int c=-1;c<=1;c++)for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++){int I=(((i+a)%per)+per)%per;float dx=i+a+hs(I,j+b,k+c)-x,dy=j+b+hs(I+57,j+b,k+c)-y,dz=k+c+hs(I,j+b+91,k+c)-z;float d=dx*dx+dy*dy+dz*dz;if(d<m)m=d;}return 1-sqrtf(m);}
static int T;
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
// x en unites (periode PX), y hauteur, z profondeur
static float dens(float x,float y,float z,int fin){
 float g=vn(x*.5f,3,z*.5f,PX/2)*.65f+vn(x,7,z,PX)*.35f;float d;
 if(T==0){float h=.25f+1.75f*ss(.34f,.74f,g)*(.35f+.65f*ss(0,4.5f,z));float b=wo(x*1,y*1.1f,z,PX)*.55f+wo(x*2,y*2.2f,z*2,PX*2)*.28f;d=(h-y)*1.15f+b-.72f;}
 else if(T==1){float c=ss(.60f,.82f,g);float yy=(y-1.f)/(.16f+.42f*c);yy=yy<0?yy*1.7f:yy;float b=wo(x*1,y*1.6f,z,PX)*.5f+wo(x*2,y*3,z*2,PX*2)*.3f;d=c*1.3f-yy*yy*.75f+b-1.22f;}
 else {float w=vn(x*1.f,5,z,PX)-.5f,c=ss(.38f,.72f,g);float Y=y-.55f-w*.35f,yy=Y/.26f;d=c*.95f-yy*yy*.55f+vn(x*1.f,Y*7+w*5,z*2,PX)*.55f+vn(x*3.f,Y*16+w*9,z*3,PX*3)*.35f-1.02f;}
 if(fin&&d>-.35f)d+=(vn(x*8,y*9,z*8,PX*8)-.5f)*.30f+(vn(x*16,y*18,z*16,PX*16)-.5f)*.16f+(vn(x*32,y*36,z*32,PX*32)-.5f)*.08f;
 return d<=0?0:(d>1?1:d);}
int main(int c,char**v){T=atoi(v[1]);int W=atoi(v[2]),H=atoi(v[3]);SD=atoi(v[4]);PX=T==2?6:12;float u=(float)PX/W,top=H*u*.93f-.05f;float*o=malloc(sizeof(float)*2*W*H);float K=T==2?2.6f:8.f;
 float lx=-.80f,ly=.42f,lz=-.43f;
 #pragma omp parallel for schedule(dynamic,2)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float x0=i*u,y0=top-j*u,tr=1,lu=0;float dz=.05f,inc=T==0?.16f:0;
  for(float z=hs(i,j,9)*dz;z<6&&tr>.01f;z+=dz){float y=y0-inc*z*.0f+inc*(3-z)*-.5f;float d=dens(x0,y,z,1);if(d<=0)continue;float s=0;for(int q=0;q<7;q++){float l=.06f+.11f*q*(1+q*.12f);s+=dens(x0+lx*l,y+ly*l,z+lz*l,q<2)*(.11f+.03f*q);}
   float be=.72f*expf(-s*K*.42f)+.28f*expf(-s*K*.10f),po=1-expf(-d*5.f);float e=be*(.45f+.55f*po)*1.05f+.30f+.12f*ss(-.3f,1.6f,y);float a=1-expf(-d*K*dz);lu+=tr*a*e;tr*=1-a;}
  float a=1-tr;o[2*(j*W+i)]=a>.002f?lu/a:0;o[2*(j*W+i)+1]=a;}
 fwrite(o,8,W*H,stdout);return 0;}
