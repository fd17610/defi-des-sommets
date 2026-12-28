// relief : terrain procedural + erosion + rendu. usage: r scene(0 fournaise,1 mtblanc) W H aa
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 2000
typedef struct{float x,y,z;}V;
static float H[N*N],E[N*N],AO[N*N],SH[N*N],D[N*N];static int S;
static V v(float x,float y,float z){V a={x,y,z};return a;}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static V nrm(V a){return mul(a,1/sqrtf(dot(a,a)));}
static V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static V mixv(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
static float cl(float x){return x<0?0:x>1?1:x;}static float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static float hs(int x,int y){unsigned n=x*374761393u+y*668265263u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static float ns(float x,float y){int i=floorf(x),j=floorf(y);float u=x-i,w=y-j;u=u*u*u*(u*(u*6-15)+10);w=w*w*w*(w*(w*6-15)+10);
 return (hs(i,j)*(1-u)+hs(i+1,j)*u)*(1-w)+(hs(i,j+1)*(1-u)+hs(i+1,j+1)*u)*w;}
static float fbm(float x,float y,int o){float a=.5,s=0;for(;o--;){s+=a*ns(x,y);a*=.5;float t=x*1.6-y*1.2;y=x*1.2+y*1.6+7.3;x=t+3.1;}return s;}
static float rid(float x,float y,int o){float a=.5,s=0,p=1;for(;o--;){float n=1-fabsf(2*ns(x,y)-1);n*=n;s+=a*n*p;p=cl(n*1.4);a*=.5;float t=x*1.6-y*1.2;y=x*1.2+y*1.6+7.3;x=t+3.1;}return s;}

static float samp(float*F,float x,float z){float a=(x+1)*.5f*(N-1),b=(z+1)*.5f*(N-1);if(a<0)a=0;if(b<0)b=0;if(a>N-2)a=N-2;if(b>N-2)b=N-2;int i=a,j=b;a-=i;b-=j;float*p=F+j*N+i;return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[N]*(1-a)+p[N+1]*a)*b;}
static float NX[N*N],NZ[N*N];static V norm_(float x,float z){return nrm(v(samp(NX,x,z),1,samp(NZ,x,z)));}
// montagnes reelles. usage: r3 ordre W H aa
static unsigned char *SA;static float KM,EX,Hmax;static V sun,O,F,R_,U;static float foc;static int W,HH;
#define LIM 2.8f
typedef struct{float az,ex,d,ch;int cote;float w;float snow,ssl;float tree,veg;V r1,r2,g1,g2,fo;V sc,am,fg;float fd,sa,se;int lava,mer,neigeSat;float det;float base;}MT;
#define C3(a,b,c) {a,b,c}
// az: d'ou regarde la camera (deg depuis le nord) ; ex: accentuation verticale ; d: distance (demi-carres) ; ch: hauteur camera (fraction du sommet)
static MT T[15]={
[1]={222,1.75,1.16,.60,-1,.80,1e9,0,1150,1500,C3(.09,.075,.06),C3(.22,.18,.13),C3(.05,.12,.03),C3(.12,.20,.055),C3(.022,.07,.02),C3(1.6,1.38,1.08),C3(.30,.42,.60),C3(.60,.74,.88),.42,-62,30,0,1,0,7,0},
[2]={228,1.7,.98,.66,-1,.55,1e9,0,1050,1330,C3(.15,.14,.115),C3(.36,.33,.26),C3(.06,.12,.035),C3(.15,.19,.07),C3(.024,.068,.024),C3(1.4,1.28,1.1),C3(.34,.43,.54),C3(.64,.73,.80),.44,-58,32,0,0,0,6,100},
[3]={292,1.75,1.05,.74,1,.60,1e9,0,1650,2600,C3(.24,.21,.18),C3(.46,.42,.36),C3(.26,.23,.09),C3(.40,.33,.14),C3(.055,.085,.04),C3(1.6,1.25,.85),C3(.26,.36,.58),C3(.62,.72,.84),.40,62,24,0,0,0,6,420},
[4]={112,2.0,1.02,.74,-1,.0,1e9,0,900,1500,C3(.040,.037,.040),C3(.125,.105,.098),C3(.05,.085,.035),C3(.09,.12,.05),C3(.024,.055,.02),C3(1.55,.80,.48),C3(.28,.34,.58),C3(.23,.20,.33),.40,-68,16,1,1,0,5,0},
[5]={168,1.75,1.12,.62,-1,.70,2650,.55,1500,1900,C3(.035,.033,.038),C3(.12,.11,.112),C3(.05,.07,.035),C3(.10,.11,.06),C3(.022,.042,.02),C3(.62,.72,1.05),C3(.17,.23,.43),C3(.09,.11,.22),.40,-60,34,1,0,0,7,0},
[6]={8,1.45,1.0,.52,-1,.45,2650,.40,1700,2350,C3(.12,.085,.085),C3(.25,.18,.18),C3(.11,.14,.07),C3(.19,.19,.10),C3(.03,.075,.035),C3(1.85,1.12,.84),C3(.38,.40,.66),C3(.86,.68,.74),.38,-66,19,0,0,0,7,800},
[7]={152,1.9,1.18,.72,-1,.80,3850,.62,1500,2300,C3(.12,.07,.05),C3(.30,.17,.115),C3(.15,.12,.06),C3(.22,.17,.08),C3(.04,.06,.03),C3(1.05,.90,1.0),C3(.20,.26,.50),C3(.16,.20,.38),.36,-64,24,0,0,0,8,300},
[8]={346,1.15,1.02,.86,1,.55,2750,.60,1850,2300,C3(.18,.155,.14),C3(.39,.34,.29),C3(.12,.16,.055),C3(.23,.24,.10),C3(.026,.055,.026),C3(1.5,1.12,.74),C3(.24,.36,.62),C3(.60,.68,.82),.40,66,25,0,0,1,10,1000},
[9]={180,1.22,.98,.42,1,.0,-100,.66,-1e4,-1e4,C3(.105,.09,.085),C3(.27,.235,.215),C3(.6,.66,.76),C3(.66,.71,.8),C3(.6,.66,.76),C3(1.5,1.22,.92),C3(.20,.32,.60),C3(.72,.83,.94),.34,-66,19,0,0,0,10,1900},
[10]={186,1.30,1.02,.80,-1,.60,3650,.35,2350,3000,C3(.15,.125,.105),C3(.31,.26,.215),C3(.13,.155,.055),C3(.27,.25,.11),C3(.03,.06,.028),C3(1.5,1.22,.92),C3(.25,.36,.60),C3(.62,.74,.88),.40,-62,27,0,0,1,10,2100},
[11]={14,1.85,1.08,.60,-1,.72,5250,.40,2900,3700,C3(.15,.105,.075),C3(.32,.235,.165),C3(.24,.20,.07),C3(.36,.28,.12),C3(.03,.07,.025),C3(1.8,1.22,.74),C3(.30,.36,.56),C3(.86,.74,.60),.38,-64,20,0,0,1,9,1100},
[12]={352,1.12,1.06,.66,1,.25,1500,.60,900,1300,C3(.12,.12,.14),C3(.26,.25,.27),C3(.11,.13,.09),C3(.19,.20,.14),C3(.03,.05,.04),C3(.80,1.0,1.12),C3(.17,.25,.45),C3(.16,.27,.40),.38,58,32,0,0,1,12,900},
[13]={184,1.18,1.0,.86,1,.78,5400,.52,-1e4,-1e4,C3(.24,.125,.075),C3(.49,.31,.20),C3(.3,.2,.12),C3(.4,.28,.16),C3(.2,.16,.07),C3(1.7,1.2,.80),C3(.24,.33,.58),C3(.76,.72,.72),.38,64,24,0,0,1,12,3300},
[14]={350,1.15,.98,.84,1,.12,5600,.74,-1e4,-1e4,C3(.07,.066,.08),C3(.21,.185,.18),C3(.2,.17,.13),C3(.28,.24,.18),C3(.12,.12,.08),C3(1.95,1.24,.74),C3(.20,.30,.60),C3(.52,.60,.80),.38,66,22,0,0,1,14,5000}};
static MT Z;
static float K; // unites par metre (horizontal)
static float mt(float y){return y/(K*EX);} // hauteur -> metres
static void cam(V o,V t,float f){O=o;F=nrm(add(t,mul(o,-1)));R_=nrm(crs(v(0,1,0),F));U=crs(F,R_);foc=f;}
static float hit(V o,V d,float tm){float t=.012f,pt=t;for(int i=0;i<1500&&t<tm;i++){V p=add(o,mul(d,t));if(fabsf(p.x)>LIM||fabsf(p.z)>LIM){if((p.x>LIM&&d.x>0)||(p.x<-LIM&&d.x<0)||(p.z>LIM&&d.z>0)||(p.z<-LIM&&d.z<0)){return -1;}t+=.02f;pt=t;continue;}
  float g=p.y-samp(H,p.x,p.z);if(g<0){float a=pt,b=t;for(int k=0;k<10;k++){float m=(a+b)/2;V q=add(o,mul(d,m));if(q.y<samp(H,q.x,q.z))b=m;else a=m;}return b;}
  if(p.y>Hmax*1.02f&&d.y>0)return -1;pt=t;t+=fmaxf(.0004f+t*.0004f,g*.28f);}return -1;}
static V sat(float x,float z){float a=(x+1)*.5f*(N-1),b=(z+1)*.5f*(N-1);if(a<0)a=0;if(b<0)b=0;if(a>N-2)a=N-2;if(b>N-2)b=N-2;int i=a,j=b;a-=i;b-=j;V c=v(0,0,0);for(int k=0;k<4;k++){unsigned char*p=SA+3*((N-1-(j+(k>>1)))*N+i+(k&1));float w=((k&1)?a:1-a)*((k>>1)?b:1-b);c=add(c,mul(v(p[0]/255.f,p[1]/255.f,p[2]/255.f),w));}return c;}
static V shade(V p,float t,V d){V n=norm_(p.x,p.z);float h=mt(p.y),sl=n.y,n1=fbm(p.x*26+S,p.z*26,5),n2=fbm(p.x*130,p.z*130,6);int in=fabsf(p.x)<1&&fabsf(p.z)<1;V c;V n0=n;{float st=cl((1-n.y)*2.2f),q=430,e=.35f,am=(.10f+.55f*st)*(t<1.6f?1:.5f);float b0=rid(p.x*q,p.z*q,4),b1=rid(p.x*q+e,p.z*q,4),b2=rid(p.x*q,p.z*q+e,4),q2=120,c0=rid(p.x*q2+5,p.z*q2,4),c1=rid(p.x*q2+5+e,p.z*q2,4),c2=rid(p.x*q2+5,p.z*q2+e,4);n=nrm(v(n.x-((b1-b0)+(c1-c0)*1.3f)*am,n.y,n.z-((b2-b0)+(c2-c0)*1.3f)*am));}
 float f=1-expf(-powf(t*Z.fd,2.3f)-.10f*t*expf(-(p.y-Z.base*K*EX)*9));
 if(Z.mer&&h<1.5f){V w=nrm(v((fbm(p.x*90,p.z*180,3)-.45f)*.12f,1,(fbm(p.x*90+9,p.z*180,3)-.45f)*.12f));float fr=.04f+.8f*powf(1-fmaxf(0,-dot(d,w)),4);V hf=nrm(add(sun,mul(d,-1)));float sp=powf(fmaxf(0,dot(hf,w)),200)*1.8f;c=add(mixv(v(.012,.075,.13),mul(Z.fg,.75f),cl(fr)),v(sp,sp*.9f,sp*.7f));return mixv(c,Z.fg,cl(f));}
 float sh=samp(SH,p.x,p.z),ao=samp(AO,p.x,p.z);V ro=mixv(Z.r1,Z.r2,n1*.65f+n2*.35f);ro=mul(ro,.78f+.44f*ns(h*.018f+n1*7,p.x*7+p.z*5));
 float dh=(n1-.5f)*(Z.tree>0?Z.veg*.22f:0);
 c=mixv(ro,mixv(Z.g1,Z.g2,n1),ss(Z.veg+120,Z.veg-160,h+dh)*ss(.45,.68,sl));c=mixv(c,mul(Z.fo,.5f+n2*1.3f),ss(Z.tree+90,Z.tree-110,h+dh)*ss(.36,.56,sl));
 float sn=0;if(Z.w>0){V s=sat(p.x,p.z);float l=.3f*s.x+.6f*s.y+.1f*s.z,mn=fminf(s.x,fminf(s.y,s.z)),nu=ss(.42,.62,mn);if(Z.neigeSat&&h>Z.snow*.80f)sn=nu;V q=v(s.x*s.x,s.y*s.y,s.z*s.z);float gn=S==1||S==2||S==6?1.55f:S==5||S==7||S==11||S==3?1.75f:1.15f;q=mul(q,gn);if(S==1||S==2){q.z*=.50f;q.x*=1.45f;q=mul(q,.92f);}q=mul(q,.80f+.40f*n2);c=mixv(c,q,Z.w*(1-nu)*(in?1:.7f));if(S==14)c=mixv(c,ro,.0f);(void)l;}
 sl=n0.y*.72f+n.y*.28f;float bd=.20f*(rid(p.x*70+S,p.z*70,6)-.42f)+.10f*(ns(h*.012f+n1*4,p.x*9)-.5f);if(S==6||S==5||S==7||S==11)bd=0;sl-=bd;float g=S==6?.10f*(rid(atan2f(p.z,p.x)*9,2,3)-.45f)*4200:0;
 if(Z.snow<1e8){float a=ss(Z.snow-150,Z.snow+350,h+(n1-.5f)*900*(Z.snow>0?1:0)+g)*ss(Z.ssl-.05f,Z.ssl+.05f,sl+.10f*(n2-.5f)+.10f*(n1-.5f));if(Z.neigeSat){float ro_=ss(Z.ssl-.12f,Z.ssl-.01f,sl+.08f*(n2-.5f));sn=S==11?fmaxf(sn,a*.8f)*ro_:fmaxf(sn*ro_,a);}else sn=a;c=mixv(c,v(.70,.75,.84),sn);}
 float nl=fmaxf(0,dot(n,sun));V L=add(mul(Z.sc,nl*sh*1.28f),mul(Z.am,ao*(.55f+.45f*n.y)));if(sn>.1f)L=add(L,mul(v(.05,.07,.12),ao*sn));c=v(c.x*L.x,c.y*L.y,c.z*L.z);return mixv(c,Z.fg,cl(f)*.92f);}
static float tm(float x){x*=1.05f;x=x*(2.51f*x+.03f)/(x*(2.43f*x+.59f)+.14f);return powf(cl(x),1/2.2f);}
static int proj(V p,float*X,float*Y){V d=add(p,mul(O,-1));float z=dot(d,F);if(z<=.005)return 0;*X=.5f+dot(d,R_)/z*foc*HH/W;*Y=.5f-dot(d,U)/z*foc;return 1;}
static int vis(V p){V d=add(add(p,v(0,.0035,0)),mul(O,-1));float l=sqrtf(dot(d,d));float t=hit(O,mul(d,1/l),l-.004f);return t<0;}
static V dirA(float a){a*=.0174533f;return v(sinf(a),0,cosf(a));}
// camera cadree : le point A (sommet ou cible) a la hauteur ya, le point B a la hauteur yb, axe horizontal decale
static void cadre(V o,V A,float ya,V B,float yb,V axe,float xa){V h=v(axe.x-o.x,0,axe.z-o.z);h=nrm(h);float dA=(A.x-o.x)*h.x+(A.z-o.z)*h.z,dB=(B.x-o.x)*h.x+(B.z-o.z)*h.z;float tA=atan2f(A.y-o.y,dA),tB=atan2f(B.y-o.y,dB),lo=-1.3f,hi=1.f,f=1;
 for(int k=0;k<60;k++){float p=(lo+hi)/2;float u=tanf(tA-p),w=tanf(tB-p);f=(yb-ya)/(u-w);float y=.5f-u*f;if(y<ya)lo=p;else hi=p;}float p=(lo+hi)/2;V f3=v(h.x*cosf(p),sinf(p),h.z*cosf(p));cam(o,add(o,f3),f);
 // decalage lateral : tourne pour placer A en xa
 for(int k=0;k<8;k++){float X,Y;proj(A,&X,&Y);float e=(X-xa)*W/HH/foc;float c=cosf(e*.9f),s=sinf(e*.9f);V g=v(F.x*c+F.z*s,F.y,-F.x*s+F.z*c);cam(o,add(o,g),foc);}}
static float PN[4000][2];static int nN=0;static V sommetN;
/* points choisis sur l'image d'ensemble, retrouves sur le relief */
static void nouveau(void){static const float Q[][2]={{0.07f,0.925f},{0.155f,0.93f},{0.25f,0.915f},{0.35f,0.875f},{0.46f,0.835f},{0.56f,0.805f},{0.632f,0.76f},{0.622f,0.712f},{0.55f,0.688f},{0.475f,0.674f},{0.437f,0.636f},{0.462f,0.592f},{0.52f,0.56f},{0.583f,0.537f},{0.617f,0.497f},{0.602f,0.45f},{0.582f,0.41f},{0.579f,0.355f}};int n=sizeof Q/sizeof Q[0];static float X[64][2];int k=0;
 for(int i=0;i<n;i++){V d=nrm(add(F,add(mul(R_,(Q[i][0]-.5f)*W/HH/foc),mul(U,(.5f-Q[i][1])/foc))));float t=hit(O,d,9);if(t<0){printf("rate %d\n",i);continue;}V p=add(O,mul(d,t));X[k][0]=p.x;X[k][1]=p.z;k++;}
 X[k][0]=sommetN.x;X[k][1]=sommetN.z;k++;static float T_[4000][2];int m=0;
 for(int i=0;i<k-1;i++)for(int q=0;q<14;q++){float t=q/14.f;for(int c=0;c<2;c++){float a=X[i?i-1:0][c],b=X[i][c],e=X[i+1][c],f=X[i+2<k?i+2:k-1][c];T_[m][c]=b+.5f*t*((e-a)+t*((2*a-5*b+4*e-f)+t*(3*(b-e)+f-a)));}m++;}
 T_[m][0]=sommetN.x;T_[m][1]=sommetN.z;m++;for(int i=0;i<m;i++){PN[m-1-i][0]=T_[i][0];PN[m-1-i][1]=T_[i][1];}nN=m;}
int main(int a,char**g){S=atoi(g[1]);Z=T[S];W=atoi(g[2]);HH=atoi(g[3]);int A=atoi(g[4]);char fn[64];static const float km[15]={0,15,11,18,20,32,32,40,26,15,30,48,40,30,30};KM=km[S];EX=Z.ex;K=1/(KM*500);
 float*B=malloc(sizeof(float)*N*N);SA=malloc(3*N*N);sprintf(fn,"data/%d.h2",S);FILE*f=fopen(fn,"rb");if(fread(B,4,N*N,f)!=N*N)return 1;fclose(f);sprintf(fn,"data/%d.sat",S);f=fopen(fn,"rb");if(fread(SA,3,N*N,f)!=N*N)return 1;fclose(f);
 #pragma omp parallel for
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){int J=N-1-j;float h=B[J*N+i];float gx=(B[J*N+(i<N-2?i+2:i)]-B[J*N+(i>1?i-2:i)])/(KM*2),gy=(B[(J<N-2?J+2:J)*N+i]-B[(J>1?J-2:J)*N+i])/(KM*2);float s=fminf(1.4f,sqrtf(gx*gx+gy*gy));float x=2.f*i/(N-1)-1,z=2.f*j/(N-1)-1;
  float dt=(rid(x*44+S,z*44,5)-.42f)*Z.det*2.6f*(.15f+s)+(fbm(x*150,z*150,3)-.5f)*Z.det*.7f*(.2f+s);if(Z.mer&&h<2){h=0;dt=0;}H[j*N+i]=(h+dt)*K*EX;if(H[j*N+i]<0)H[j*N+i]=0;}
 V top=v(0,0,0);for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=2.f*i/(N-1)-1,z=2.f*j/(N-1)-1;if(hypotf(x,z)<(S==9?.25:.08)&&H[j*N+i]>top.y)top=v(x,H[j*N+i],z);}Hmax=top.y;for(int i=0;i<N*N;i++)if(H[i]>Hmax)Hmax=H[i];
 sommetN=top; V dc=dirA(Z.az);{V s=dirA(Z.az+Z.sa);float e=Z.se*.0174533f;sun=nrm(v(s.x*cosf(e),sinf(e),s.z*cosf(e)));}
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=2.f*i/(N-1)-1,z=2.f*j/(N-1)-1,h=H[j*N+i],m=1;for(float t=.004;t<1.1;t*=1.10f){float q=samp(H,x+sun.x*t,z+sun.z*t);if(fabsf(x+sun.x*t)>1||fabsf(z+sun.z*t)>1)break;m=fminf(m,.5f+(h+sun.y*t-q)/t*26);if(m<0)break;}SH[j*N+i]=cl(m);
  float s=0;for(int k=0;k<10;k++){float an=k*.6283f,b=0;for(float t=.004;t<.25;t*=1.7f)b=fmaxf(b,(samp(H,x+cosf(an)*t,z+sinf(an)*t)-h)/t);s+=1-b/sqrtf(1+b*b);}AO[j*N+i]=powf(s/10,1.4f);}
 for(int q=0;q<2;q++){float*A_=q?AO:SH;for(int it=0;it<3;it++){memcpy(D,A_,sizeof H);
 #pragma omp parallel for
 for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){float*p=D+j*N+i;A_[j*N+i]=(4*p[0]+2*(p[1]+p[-1]+p[N]+p[-N])+p[N+1]+p[N-1]+p[-N+1]+p[-N-1])/16;}}}
 // normales lissees, calculees une fois : pas de trame liee a la grille
 {memcpy(D,H,sizeof H);static float tmp[N*N];for(int it=0;it<2;it++){
 #pragma omp parallel for
 for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){float*p=D+j*N+i;tmp[j*N+i]=(4*p[0]+2*(p[1]+p[-1]+p[N]+p[-N])+p[N+1]+p[N-1]+p[-N+1]+p[-N-1])/16;}
 for(int q=0;q<N*N;q++)if(tmp[q]!=0)D[q]=tmp[q];}
 #pragma omp parallel for
 for(int j=2;j<N-2;j++)for(int i=2;i<N-2;i++){float*p=D+j*N+i;float e=2.f/(N-1);NX[j*N+i]=-((p[1]-p[-1])*2+(p[2]-p[-2]))/(8*e);NZ[j*N+i]=-((p[N]-p[-N])*2+(p[2*N]-p[-2*N]))/(8*e);}
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){int J=j<2?2:j>N-3?N-3:j,I=i<2?2:i>N-3?N-3:i;NX[j*N+i]=NX[J*N+I];NZ[j*N+i]=NZ[J*N+I];}}
 // camera large
 float hb=samp(H,top.x+dc.x*Z.d*.62f,top.z+dc.z*Z.d*.62f);V lat=v(dc.z,0,-dc.x);V o0=add(top,mul(dc,Z.d*1.32f));o0.y=fmaxf(hb+(top.y-hb)*Z.ch,samp(H,o0.x,o0.z)+.05f);for(float t=.1;t<.9;t+=.05){V q=add(o0,mul(add(top,mul(o0,-1)),t));float g2=samp(H,q.x,q.z)+.02f-q.y;if(g2>0&&t<.8)o0.y+=g2/(1-t)*.9f;}
 V bas=add(top,mul(dc,Z.d*.66f));bas.y=samp(H,bas.x,bas.z);cadre(o0,top,.30f,bas,.93f,top,.56f);
 // lave
 if(Z.lava){float cx=top.x,cz=top.z;if(S==4){cx=.0225f;cz=.0f;}float az0=atan2f(dc.z,dc.x);float st[7]={-.55f,-.2f,.35f,.75f,-1.0f,.1f,1.3f};int ln[7]={900,520,760,420,560,1000,380};for(int k=0;k<7;k++){float r0=S==4?.062f:.012f,x=cx+cosf(az0+st[k])*r0,z=cz+sinf(az0+st[k])*r0,px=cosf(az0+st[k]),pz=sinf(az0+st[k]);for(int l=0;l<ln[k];l++){float e=.006f;float gx=samp(H,x-e,z)-samp(H,x+e,z),gz=samp(H,x,z-e)-samp(H,x,z+e),m=hypotf(gx,gz)+1e-6f,w=(fbm(x*40+k*9,z*40,3)-.45f)*3;px=px*.93f+.07f*(gx/m*1.2f+cosf(az0+st[k])*.35f-w*gz/m);pz=pz*.93f+.07f*(gz/m*1.2f+sinf(az0+st[k])*.35f+w*gx/m);m=hypotf(px,pz);px/=m;pz/=m;x+=px*.0006f;z+=pz*.0006f;float wd=.0021f+.0026f*fbm(l*.02f,k*3,3),it=1-.72f*l/ln[k];int ci=(x+1)*.5*(N-1),cj=(z+1)*.5*(N-1);for(int J=-10;J<=10;J++)for(int I=-10;I<=10;I++){int q=(cj+J)*N+ci+I;if(q<0||q>=N*N)continue;float X=2.f*(ci+I)/(N-1)-1-x,Y=2.f*(cj+J)/(N-1)-1-z,ee=it*expf(-(X*X+Y*Y)/(wd*wd));if(ee>E[q])E[q]=ee;}}}}
 // sentier
 enum{M=400};static float ct[M*M],di[M*M];static int pr[M*M];static char dn[M*M];float RG=1;
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<M;j++)for(int i=0;i<M;i++){float x=2.f*i/(M-1)-1,z=2.f*j/(M-1)-1;V p=v(x,samp(H,x,z),z);float X,Y;int ok=proj(p,&X,&Y)&&X>.10&&X<.93&&Y<.97&&vis(p);ct[j*M+i]=(ok?1:7)+samp(E,x,z)*25+(Z.mer&&mt(p.y)<2?60:0);}
 float sf=S==10?.46f:S==12?.48f:S==3?.52f:.62f;V de=add(top,add(mul(dc,Z.d*sf),mul(lat,-Z.cote*Z.d*sf*.36f)));if(Z.mer)for(int k=0;k<60&&samp(H,de.x,de.z)<12*K*EX;k++)de=add(de,mul(add(top,mul(de,-1)),.02f));
 #define ID(x) (int)(((x)+1)*.5f*(M-1)+.5f)
 int src=ID(de.z)*M+ID(de.x),dst=ID(top.z)*M+ID(top.x);for(int i=0;i<M*M;i++)di[i]=1e9;di[src]=0;pr[src]=-1;float sc=1/(K*EX)/(KM*500);
 {int*hp=malloc(sizeof(int)*M*M*12);float*hk=malloc(sizeof(float)*M*M*12);int n=0;
 #define PUSH(q,k) {int c=n++;while(c&&hk[(c-1)/2]>(k)){hp[c]=hp[(c-1)/2];hk[c]=hk[(c-1)/2];c=(c-1)/2;}hp[c]=q;hk[c]=k;}
 PUSH(src,0);while(n){int q=hp[0];n--;int l=hp[n];float lk=hk[n];int c=0;for(;;){int e=2*c+1;if(e>=n)break;if(e+1<n&&hk[e+1]<hk[e])e++;if(hk[e]>=lk)break;hp[c]=hp[e];hk[c]=hk[e];c=e;}hp[c]=l;hk[c]=lk;if(dn[q])continue;dn[q]=1;if(q==dst)break;int i=q%M,j=q/M;float hh=samp(H,2.f*i/(M-1)-1,2.f*j/(M-1)-1);
  for(int J=-2;J<=2;J++)for(int I=-2;I<=2;I++){if(!I&&!J)continue;int x=i+I,y=j+J;if(x<1||y<1||x>=M-1||y>=M-1)continue;int w=y*M+x;float ds=hypotf(I,J)*2/(M-1),dh=samp(H,2.f*x/(M-1)-1,2.f*y/(M-1)-1)-hh;float sl=dh/ds*sc;float k=di[q]+ds*ct[w]*(1+7*sl*sl+(sl<0?3.5f:0));if(k<di[w]){di[w]=k;pr[w]=q;PUSH(w,k);}}}}
 static float P[4000][2],Q[4000][2];int np=0;for(int q=dst;q>=0;q=pr[q]){P[np][0]=2.f*(q%M)/(M-1)-1;P[np][1]=2.f*(q/M)/(M-1)-1;np++;}P[0][0]=top.x;P[0][1]=top.z;(void)RG;
 for(int k=0;k<5;k++){memcpy(Q,P,sizeof P);for(int i=1;i<np-1;i++)for(int c=0;c<2;c++)P[i][c]=(Q[i-1][c]+2*Q[i][c]+Q[i+1][c])/4;}
 for(int c=0;c<3;c++){
  if(c){ // camera rapprochee : cible sur le sentier, sommet en haut
   float ht=c==1?.62f:.30f,h0=samp(H,P[np-1][0],P[np-1][1]),ho=h0+(top.y-h0)*ht;int i=np-1;while(i>0&&samp(H,P[i][0],P[i][1])<ho)i--;V ci=v(P[i][0],0,P[i][1]);ci.y=samp(H,ci.x,ci.z);V dd=nrm(v(ci.x-top.x,0,ci.z-top.z));V mx_=nrm(add(mul(dc,1.0f),mul(dd,.55f)));float dist=Z.d*(c==1?.52f:.62f);V o=add(ci,mul(mx_,dist));o.y=ci.y+(top.y-h0)*(c==1?.20f:.34f);o.y=fmaxf(o.y,samp(H,o.x,o.z)+.03f);for(int r=0;r<3;r++)for(float t=.04;t<.92;t+=.04){V q=add(o,mul(add(ci,mul(o,-1)),t));float g2=samp(H,q.x,q.z)+.008f-q.y;if(g2>0)o.y+=g2/(1-t)*.6f;}
   V ax=mixv(ci,top,.35f);cadre(o,top,c==1?.17f:.13f,ci,.60f,ax,.56f);float X,Y;proj(ci,&X,&Y);if(X<.38||X>.74){float e=(X-(X<.38?.42f:.70f))*W/HH/foc;float cc=cosf(e*.9f),s=sinf(e*.9f);V g3=v(F.x*cc+F.z*s,F.y,-F.x*s+F.z*cc);cam(O,add(O,g3),foc);}}
  if(c==0)nouveau();static float G0[4000][2];memcpy(G0,P,sizeof P);int n0=np;if(nN){memcpy(P,PN,sizeof P);np=nN;}sprintf(fn,"o/path%d_%d.txt",S,c);f=fopen(fn,"w");int nv=0,nt=0;for(int i=np-1;i>0;i--)for(int k=0;k<4;k++){float t=k/4.f,x=P[i][0]*(1-t)+P[i-1][0]*t,z=P[i][1]*(1-t)+P[i-1][1]*t;V p=v(x,samp(H,x,z)+.0012f,z);float X=-9,Y=-9;int q=proj(p,&X,&Y),w=vis(p);nt++;nv+=w;fprintf(f,"%.5f %.5f %.1f %d\n",X,Y,mt(p.y),q&&w);}fclose(f);memcpy(P,G0,sizeof P);np=n0;
  float X=0,Y=0;V cr=top;if(S==4){cr=v(.0225f,0,0);cr.y=samp(H,.0225f+dc.x*.04f,dc.z*.04f);}proj(cr,&X,&Y);printf("%d cam%d sommet %.3f %.3f foc %.2f sentier visible %d%% np %d depart %.0f m\n",S,c,X,Y,foc,100*nv/nt,np,mt(samp(H,P[np-1][0],P[np-1][1])));fflush(stdout);
  unsigned char*Bb=malloc(W*HH*4),*G=malloc(W*HH);
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<HH;j++)for(int i=0;i<W;i++){V s=v(0,0,0);float al=0,em=0;for(int k=0;k<A*A;k++){float x=(i+(k%A+.5f)/A)/W-.5f,y=.5f-(j+(k/A+.5f)/A)/HH;V d=nrm(add(F,add(mul(R_,x*W/HH/foc),mul(U,y/foc))));float t=hit(O,d,9);if(t>0){V p=add(O,mul(d,t));V q=shade(p,t,d);float far=fmaxf(fabsf(p.x),fabsf(p.z)),w=1-ss(.97,1.10,far);s=add(s,mul(v(tm(q.x),tm(q.y),tm(q.z)),w));al+=w;if(Z.lava)em+=samp(E,p.x,p.z)*(fabsf(p.x)<1&&fabsf(p.z)<1)*(.65f+.7f*fbm(p.x*220,p.z*220,3));}}
   unsigned char*b=Bb+(j*W+i)*4;if(al>0)s=mul(s,1/al);b[0]=s.x*255;b[1]=s.y*255;b[2]=s.z*255;b[3]=255*al/(A*A);G[j*W+i]=255*cl(em/(A*A));}
  sprintf(fn,"o/im%d_%d.raw",S,c);f=fopen(fn,"wb");fwrite(Bb,4,W*HH,f);fclose(f);sprintf(fn,"o/em%d_%d.raw",S,c);f=fopen(fn,"wb");fwrite(G,1,W*HH,f);fclose(f);free(Bb);free(G);}
}
