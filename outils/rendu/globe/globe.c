// Globe : lit des etats de camera (2 par image : obturateur ouvert / ferme), ecrit du rgb24
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 1480
#define H 966
typedef unsigned char u8;static u8*rd(const char*n,size_t s){u8*b=malloc(s);FILE*f=fopen(n,"rb");if(!f||fread(b,1,s,f)!=s){fprintf(stderr,"lecture %s\n",n);exit(1);}fclose(f);return b;}
static inline float s1(const u8*t,int w,int h,float x,float y,int wrap){x-=.5f;y-=.5f;int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;int i1=i+1,j1=j+1;if(wrap){i=(i%w+w)%w;i1=(i1%w+w)%w;}else{i=i<0?0:i>=w?w-1:i;i1=i1<0?0:i1>=w?w-1:i1;}j=j<0?0:j>=h?h-1:j;j1=j1<0?0:j1>=h?h-1:j1;
 return ((t[j*(size_t)w+i]*(1-a)+t[j*(size_t)w+i1]*a)*(1-b)+(t[j1*(size_t)w+i]*(1-a)+t[j1*(size_t)w+i1]*a)*b)*(1/255.f);}
static inline void s3(const u8*t,int w,int h,float x,float y,int wrap,float*o){x-=.5f;y-=.5f;int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;int i1=i+1,j1=j+1;if(wrap){i=(i%w+w)%w;i1=(i1%w+w)%w;}else{i=i<0?0:i>=w?w-1:i;i1=i1<0?0:i1>=w?w-1:i1;}j=j<0?0:j>=h?h-1:j;j1=j1<0?0:j1>=h?h-1:j1;
 const u8*p=t+3*(j*(size_t)w+i),*q=t+3*(j*(size_t)w+i1),*r=t+3*(j1*(size_t)w+i),*s=t+3*(j1*(size_t)w+i1);for(int k=0;k<3;k++)o[k]=((p[k]*(1-a)+q[k]*a)*(1-b)+(r[k]*(1-a)+s[k]*a)*b)*(1/255.f);}
static float*BR;static inline float br(float x,float y){x-=floorf(x/1024)*1024;y-=floorf(y/1024)*1024;int i=x,j=y;float a=x-i,b=y-j;i&=1023;j&=1023;int i1=(i+1)&1023,j1=(j+1)&1023;return (BR[j*1024+i]*(1-a)+BR[j*1024+i1]*a)*(1-b)+(BR[j1*1024+i]*(1-a)+BR[j1*1024+i1]*a)*b;}
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
typedef struct{double la,lo,lh,cx,cy;}Cam;
int main(int c,char**v){int n=atoi(v[1]);double sla=atof(v[2])*M_PI/180,slo=atof(v[3])*M_PI/180,skm=atof(v[4]),F=atof(v[5]);int NS=atoi(v[6]);char s[64];
 u8*T=rd("c/terre.raw",3*4096*2048),*G=rd("c/masque.raw",8192*4096),*L=rd("c/nuit.raw",4096*2048),*N=rd("c/nuages.raw",4096*2048),*Z=rd("c/topo.raw",4096*2048);BR=(float*)rd("c/bruit.raw",4*1024*1024);
 sprintf(s,"c/%dA.raw",n);u8*A=rd(s,4096*4096);sprintf(s,"c/%dB.raw",n);u8*B=rd(s,4096*4096);sprintf(s,"c/%dS.raw",n);u8*S=rd(s,3*2000*2000);sprintf(s,"c/%dM.raw",n);u8*Q=rd(s,3*2000*2000);double my[3]={0,0,0};for(int i=0;i<2000*2000;i++)for(int k=0;k<3;k++)my[k]+=Q[3*i+k]/255./4e6;
 double U0[3]={cos(sla)*cos(slo),cos(sla)*sin(slo),sin(sla)},E0[3]={-sin(slo),cos(slo),0},N0[3]={-sin(sla)*cos(slo),-sin(sla)*sin(slo),cos(sla)};
 float*st=calloc(W*H,sizeof(float));srand(7);for(int k=0;k<520;k++){int x=2+rand()%(W-4),y=2+rand()%(H-4);float m=powf(rand()/(float)RAND_MAX,4)*.75f+.07f;st[y*W+x]+=m;st[y*W+x+1]+=m*.35f;st[y*W+x-1]+=m*.35f;st[(y+1)*W+x]+=m*.35f;st[(y-1)*W+x]+=m*.35f;}
 static const float jx[4]={.125f,.625f,.375f,.875f},jy[4]={.375f,.125f,.875f,.625f};static float o[W*H*3];static u8 out[W*H*3];Cam q[2];
 while(fread(q,sizeof(Cam),2,stdin)==2){memset(o,0,sizeof o);
  for(int k=0;k<NS;k++){double t=(k+.5)/NS,la=q[0].la+(q[1].la-q[0].la)*t,lo=q[0].lo+(q[1].lo-q[0].lo)*t,h=exp(q[0].lh+(q[1].lh-q[0].lh)*t),cx=q[0].cx+(q[1].cx-q[0].cx)*t,cy=q[0].cy+(q[1].cy-q[0].cy)*t;
   double U[3]={cos(la)*cos(lo),cos(la)*sin(lo),sin(la)},E[3]={-sin(lo),cos(lo),0},V[3]={-sin(la)*cos(lo),-sin(la)*sin(lo),cos(la)},d=1+h,cc=h*(2+h);
   float km=h*6371/F,/*km par pixel au centre*/wa=1-ss(1.6f,3.2f,km),wb=1-ss(.09f,.16f,km),wS=1-ss(.18f,.5f,km),nu=.42f*ss(.05f,.6f,h),li=.35f+.65f*ss(.05f,.9f,h),jr=ss(.0,1.2f,h);
   double hc=.022;float br1=h>hc?ss(.5f,.16f,h)*ss(.0f,.014f,h-hc)*(n==9?.4f:1):0;float fk=(h-hc)*6371/F;
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){double px=(x+jx[k%4]-cx)/F,py=(cy-y-jy[k%4])/F;double D[3];for(int i=0;i<3;i++)D[i]=-U[i]+E[i]*px+V[i]*py;double a=1+px*px+py*py,b=d,/* -P.D = d */ dis=b*b-a*cc;float*O=o+3*(y*W+x),C[3];
    if(dis<0){double tm=b/a,m2=d*d-b*b/a,r=sqrt(m2>0?m2:0)-1;(void)tm;float g=expf(-r/.045f)*.42f+expf(-r/.012f)*.35f;float lx=(-px*.55f+py*.6f)*F/430;float il=.35f+.65f*ss(-1.f,.8f,lx);g*=il;float e=st[y*W+x]*ss(.02f,.2f,r)*ss(.4f,1.5f,h);
     float vv=1-.35f*(float)y/H;C[0]=.013f*vv+e+g*.36f;C[1]=.026f*vv+e+g*.74f;C[2]=.036f*vv+e+g*.80f;}
    else{double tt=cc/(b+sqrt(dis)),P[3];for(int i=0;i<3;i++)P[i]=U[i]*d+D[i]*tt;double mu=(d-(P[0]*U[0]+P[1]*U[1]+P[2]*U[2]));(void)mu;
     float cosv=-(P[0]*D[0]+P[1]*D[1]+P[2]*D[2])/sqrt(a);float nx=P[0]*E[0]+P[1]*E[1]+P[2]*E[2],ny=P[0]*V[0]+P[1]*V[1]+P[2]*V[2],nz=P[0]*U[0]+P[1]*U[1]+P[2]*U[2];
     float lon=atan2(P[1],P[0])/(2*M_PI)+.5,lat=.5-asin(P[2]>1?1:P[2]<-1?-1:P[2])/M_PI;float tx=lon*4096,ty=lat*2048;
     float m=s1(G,8192,4096,tx*2,ty*2,1);double X=P[0]*E0[0]+P[1]*E0[1]+P[2]*E0[2],Y=P[0]*N0[0]+P[1]*N0[1]+P[2]*N0[2],u=P[0]*U0[0]+P[1]*U0[1]+P[2]*U0[2];X*=6371;Y*=6371;float r=fmax(fabs(X),fabs(Y));
     if(wa>0&&u>0&&r<890){float w=wa*(1-ss(780,890,r));m=m*(1-w)+w*s1(A,4096,4096,(X/900+1)*2048,(1-Y/900)*2048,0);}
     if(wb>0&&u>0&&r<98){float w=wb*(1-ss(80,98,r));m=m*(1-w)+w*s1(B,4096,4096,(X/100+1)*2048,(1-Y/100)*2048,0);}
     float t3[3];s3(T,4096,2048,tx,ty,1,t3);float tz=s1(Z,4096,2048,tx-1,ty-1,1)-s1(Z,4096,2048,tx+1,ty+1,1);float rel=1+m*tz*-3.2f;rel=rel<.5f?.5f:rel>1.6f?1.6f:rel;
     float det=1;if(km<4){float q1=br(X*1.7f+300,Y*1.7f+80)-.5f,q2=br(X*9.f,Y*9.f+400)-.5f;det=1+m*(q1*.55f*(1-ss(1.f,4.f,km))+q2*.35f*(1-ss(.1f,.7f,km)));}
     float mc=m;m=fmaxf(m,ss(.5f+76.8f/180,.5f+78.4f/180,lat));
     if(wS>0&&u>0){float z[3];s3(Q,2000,2000,(X/skm+.5)*2000,(.5-Y/skm)*2000,0,z);float D0=hypot(X,Y)/skm,pr=1-ss(.65f,1.9f,D0),g1=0,am=1,fq=26.f/skm*1024/160;for(int e=0;e<4;e++){float a1=X*fq+e*177+n*61,b1=-Y*fq+e*311;g1+=am*(br(a1-1.5f,b1-1.5f)-br(a1+1.5f,b1+1.5f));fq*=2.1f;am*=.62f;}
      float sh=1+g1*3.2f;sh=sh<.25f?.25f:sh>1.8f?1.8f:sh;for(int i=0;i<3;i++){float g=t3[i]*.9f*(1-pr)+z[i]*pr;t3[i]=t3[i]*(1-wS)+g*wS;}det=det*(1-wS)+sh*wS;rel=1+(rel-1)*(1-wS);}
     float sun=nx*-.52f+ny*.45f+nz*.72f;float day=.15f+.75f*ss(-.1f,1.02f,sun);day=day*jr+.92f*(1-jr);
     float sea[3]={.030f,.085f,.125f},co=4*mc*(1-mc)*(1-ss(.5f+76.8f/180,.5f+78.4f/180,lat));for(int i=0;i<3;i++){float la1=(.035f+.80f*t3[i])*rel*det;C[i]=(sea[i]*(1-m)+la1*m)*day;}
     C[0]+=co*.10f*day;C[1]+=co*.26f*day;C[2]+=co*.20f*day;
     float lu=s1(L,4096,2048,tx,ty,1);lu=lu*li*1.75f*(1.2f-.7f*day);C[0]+=lu*1.0f;C[1]+=lu*.74f;C[2]+=lu*.36f;
     if(wS>0&&u>0){float R=hypot(X,Y)/(skm*.5f),w=wS*(1-ss(n==9?.3f:.62f,.99f,R));if(w>0){float z[3];s3(S,2000,2000,(X/skm+.5)*2000,(.5-Y/skm)*2000,0,z);for(int i=0;i<3;i++)C[i]=C[i]*(1-w)+w*z[i]*(n==9?.74f:.88f);}}
     if(wS>0&&u>0){float R=hypot(X,Y)/(skm*.5f),q=1024/(skm*8.f),wn=1-ss(.006f,.012f,km/skm),f1=br((X*.8f+Y*.6f)*q*1.3f+900+n*83,(X*.6f-Y*.8f)*q*1.3f+n*37),f2=br(X*q*.7f+77,-Y*q*.7f+n*51);float f=ss(.50f,.84f,f1*.6f+f2*.4f+.17f*ss(.55f,1.35f,R)-.02f)*ss(.45f,1.15f,R)*wS*wn*.92f,cl=.40f+.42f*f1;C[0]=C[0]*(1-f)+f*.80f*cl;C[1]=C[1]*(1-f)+f*.95f*cl;C[2]=C[2]*(1-f)+f*1.02f*cl;}
     if(nu>0){float n1=s1(N,4096,2048,tx+30,ty,1)*nu*(1-ss(.36f,.42f,fabsf(lat-.5f))),b1=.62f*day+.05f;C[0]=C[0]*(1-n1)+n1*b1*.86f;C[1]=C[1]*(1-n1)+n1*b1*.96f;C[2]=C[2]*(1-n1)+n1*b1*1.02f;}
     float fr=powf(1-(cosv<0?0:cosv),2.6f)*ss(.15f,1.2f,h);float il=.3f+.7f*ss(-.6f,.8f,nx*-.6f+ny*.55f);C[0]+=fr*.20f*il;C[1]+=fr*.50f*il;C[2]+=fr*.55f*il;
     if(br1>0){float gx=(x-cx)*fk,gy=(y-cy)*fk;float f1=br(gx*1.1f+la*4000,gy*1.1f+500),f2=br(gx*.33f+700,gy*.33f+90);float f=ss(.42f,.78f,f1*.62f+f2*.5f)*br1*.9f;C[0]=C[0]*(1-f)+f*.60f;C[1]=C[1]*(1-f)+f*.70f;C[2]=C[2]*(1-f)+f*.74f;}}
    O[0]+=C[0];O[1]+=C[1];O[2]+=C[2];}}
  static float vg[W*H];static int pv=0;if(!pv){pv=1;for(int y=0;y<H;y++)for(int x=0;x<W;x++){float a=(x-W/2.f)/(W/2.f),b=(y-H/2.f)/(H/2.f);vg[y*W+x]=1-.34f*ss(.55f,1.9f,a*a+b*b);}}
  unsigned sd=1;for(int i=0;i<W*H;i++)for(int k=0;k<3;k++){sd=sd*1664525u+1013904223u;float z=o[3*i+k]/NS*vg[i];z=z<0?0:z;z=z>.8f?.8f+.2f*(1-expf(-(z-.8f)/.2f)):z;out[3*i+k]=(int)(z*255+(sd>>24)/256.f);}
  fwrite(out,1,sizeof out,stdout);fflush(stdout);}
 return 0;}
