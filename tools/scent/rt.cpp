// 系の味道：產品示意圖的光線追蹤程式。單位 cm。玻璃、茶湯、相思木、亞麻、棉紙、陶。
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>
#include <algorithm>
#include <atomic>
using namespace std; typedef float F;
struct V{F x,y,z;V(F a=0):x(a),y(a),z(a){}V(F a,F b,F c):x(a),y(b),z(c){}};
inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}inline V operator*(V a,F s){return{a.x*s,a.y*s,a.z*s};}
inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}inline F len(V a){return sqrtf(dot(a,a));}inline V nrm(V a){return a*(1/len(a));}
inline V crs(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline F cl(F x,F a=0,F b=1){return x<a?a:x>b?b:x;}inline F mix(F a,F b,F t){return a+(b-a)*t;}inline V mix(V a,V b,F t){return a*(1-t)+b*t;}
inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a));return t*t*(3-2*t);}
struct R{uint64_t s;F operator()(){s^=s<<13;s^=s>>7;s^=s<<17;return ((s*0x2545F4914F6CDD1DULL)>>40)*(1.f/16777216);}};
inline F h3(int x,int y,int z){uint32_t n=x*374761393u+y*668265263u+z*2147483647u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777216.f;}
F noise(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);F a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 auto L=[&](int k){return mix(mix(h3(x,y,z+k),h3(x+1,y,z+k),a),mix(h3(x,y+1,z+k),h3(x+1,y+1,z+k),a),b);};return mix(L(0),L(1),c);}
F fbm(V p){return .5f*noise(p)+.25f*noise(p*2.1f+V(7))+.125f*noise(p*4.3f+V(3))+.0625f*noise(p*8.7f);}
inline F smin(F a,F b,F k){F h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
// 2D 圓角盒，上下可不同圓角
inline F rbox2(F x,F y,F w,F h,F rt,F rb){F r=y>0?rt:rb;F qx=fabsf(x)-w+r,qy=fabsf(y)-h+r;return min(max(qx,qy),0.f)+sqrtf(max(qx,0.f)*max(qx,0.f)+max(qy,0.f)*max(qy,0.f))-r;}
inline F rbox(V p,V b,F r){V q(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);return len(V(max(q.x,0.f),max(q.y,0.f),max(q.z,0.f)))+min(max(q.x,max(q.y,q.z)),0.f)-r;}
inline F caps(V p,V a,V b,F r){V pa=p-a,ba=b-a;F h=cl(dot(pa,ba)/dot(ba,ba));return len(pa-ba*h)-r;}
inline F cyl(V p,F r){return sqrtf(p.x*p.x+p.z*p.z)-r;}
inline F rc(V p,F y0,F y1,F r,F rt,F rb){return rbox2(sqrtf(p.x*p.x+p.z*p.z),p.y-(y0+y1)*.5f,r,(y1-y0)*.5f,rt,rb);}
enum{GROUND,WOOD,REED,STONE,PAPER,SLEEVE,LINEN,BRASS,CORD,STEEL,PRINT,PP,TUBE,CAPM,BRIS,TOWEL,PAINT,HAIR};
struct Tex{int w=0,h=0;vector<uint8_t>d;F at(F u,F v){if(u<0||v<0||u>=1||v>=1||!w)return 0;F x=u*w-.5f,y=v*h-.5f;int a=max(0,(int)x),b=max(0,(int)y);int a1=min(a+1,w-1),b1=min(b+1,h-1);F s=cl(x-a),t=cl(y-b);return mix(mix(d[b*w+a],d[b*w+a1],s),mix(d[b1*w+a],d[b1*w+a1],s),t)/255;}}TX;
struct Xf{V o;F cy=1,sy=0,cx=1,sx=0,cz=1,sz=0; // 先 Z 再 X 再 Y
 Xf(){}Xf(V o,F yaw,F pit=0,F rol=0):o(o){cy=cosf(yaw);sy=sinf(yaw);cx=cosf(pit);sx=sinf(pit);cz=cosf(rol);sz=sinf(rol);}
 V dir(V p)const{V a(cy*p.x-sy*p.z,p.y,sy*p.x+cy*p.z);V b(a.x,cx*a.y+sx*a.z,-sx*a.y+cx*a.z);return V(cz*b.x+sz*b.y,-sz*b.x+cz*b.y,b.z);}
 V in(V p)const{return dir(p-o);}
 V out(V p)const{V b(cz*p.x-sz*p.y,sz*p.x+cz*p.y,p.z);V a(b.x,cx*b.y-sx*b.z,sx*b.y+cx*b.z);return V(cy*a.x+sy*a.z,a.y,-sy*a.x+cy*a.z);}};
inline F pill(V p,F y0,F y1,F r,F rt,F rb){return rc(V(p.x,p.y,p.z*1.30f),y0,y1,r,rt,rb)*.77f;}
enum{LID,REEDS,SAUCER,CARD,CSLV,CBASE,SACH,SCORD,BEAD,RCAP,RRING,RBALL,RNECK,RCAPL,TBASE,TCAP,TOPEN,TCUP,TBR,TBRH,TPASTE,TPCAP,TWL,MKH,MKF,MKB,PENC};
struct O{int k,mat;Xf t;V bc;F br;F a=0;V col;}; vector<O> ob;
struct Ves{Xf t;V bc;F br;int k;F liq;V abs;}; vector<Ves> ve; // k 0 杯 1 滾珠
F REEDL[7][3]={{-.31f,.05f,17.2f},{-.175f,-.10f,18.9f},{-.06f,.12f,17.8f},{.045f,-.13f,19.6f},{.15f,.08f,18.4f},{.255f,-.05f,17.4f},{.345f,.06f,16.2f}};
inline F fdiag(F x,F y){return y+.58f*x+.10f*sinf(x*.8f+1);}
const F FL[3]={2.55f,.35f,-1.85f};
inline F linenH(F x,F y){ // 香包：填了香料的鼓起＋斜斜的口布摺層
 F a=4.75f-.34f*(1-y*y/24.5f),b=4.95f-.30f*(1-x*x/22.5f);F u=x/a,v=y/b;F u2=u*u,v2=v*v;F e=(1-u2*u2)*(1-v2*v2);if(e<=0||fabsf(u)>=1||fabsf(v)>=1)return -.05f;
 F h=.09f+2.55f*powf(e,.72f)*(.58f+.42f*(1-u2)*(1-v2));
 h+=.20f*(fbm(V(x*.42f+3,y*.42f,1))-.45f)*e; 
 F edge=max(fabsf(u),fabsf(v));F t=fabsf(u)>fabsf(v)?y:x;h+=.13f*sinf(t*4.2f+5*noise(V(x*.7f,y*.7f,4)))*ss(.50f,.88f,edge)*ss(1.f,.94f,edge);h+=.10f*(noise(V(x*1.1f+y*.5f,y*.9f-x*.4f,8))-.5f)*e;
 F d=fdiag(x,y);for(int i=0;i<3;i++){F q=FL[i]-d;h+=.15f*ss(-.02f,.05f,q)*ss(.02f,.14f,e)+.07f*expf(-q*q*18)*(q>0)*ss(.02f,.14f,e);}
 return h;}
F sdf(const O&o,V p){switch(o.k){
 case LID:{F r=sqrtf(p.x*p.x+p.z*p.z);F d=min(rbox2(r,p.y-8.62f,3.66f,.72f,.42f,.16f),rbox2(r,p.y-7.5f,2.98f,.6f,.05f,.05f));F h=r-2.45f;return -smin(-d,-(-h),.12f)<-9?d:max(d,-max(h,-(p.y-8.35f)));}
 case REEDS:{F d=1e9;for(auto&q:REEDL){V a(q[0]*1.5f,2.15f,q[1]*1.5f),e=nrm(V(q[0],1,q[1]));V b=a+e*q[2];V pa=p-a,ba=b-a;F h=cl(dot(pa,ba)/dot(ba,ba));d=min(d,len(pa-ba*h)-.145f);}return d;}
 case SAUCER:{F r=sqrtf(p.x*p.x+p.z*p.z);F top=.34f+.62f*powf(cl((r-3.7f)/2.3f),2.2f);F d=max(max(p.y-top,-p.y+.02f),r-6.0f);F th=top-.3f;if(r>3.7f)d=max(d,-(p.y-(th-.04f)*ss(3.7f,4.6f,r)));return d*.72f-.03f;}
 case CARD:return rbox(p-V(0,4.6f,0),V(2.72f,4.6f,.05f),.03f);
 case CSLV:{F d=rbox(p-V(0,4.1f,0),V(2.95f,4.1f,.14f),.05f);return max(d,(p.y+.62f*p.x-5.9f)*.85f-.0f);}
 case CBASE:{F d=rbox(p-V(0,.95f,0),V(4.9f,.95f,2.1f),.22f);return d;}
 case SACH:{V q=p-V(0,4.95f,0);F h=linenH(q.x,q.y);F d=(fabsf(q.z)-h)*.42f;F b=max(fabsf(q.x)-4.75f,fabsf(q.y)-4.95f);return max(d,b);}
 case SCORD:{F d=1e9;V pr(0,9.3f,0);for(int i=1;i<=40;i++){F t=i/40.f,an=t*6.2832f;F w=1.02f*sinf(an);V c(w*(.55f+.45f*sinf(t*3.1416f))+.55f*sinf(t*3.1416f)*sinf(t*3.1416f),10.2f+3.9f*powf(max(0.f,sinf(t*3.1415f)),1.15f),-.75f*powf(max(0.f,sinf(t*3.1415f)),2.f));d=min(d,caps(p,pr,c,.095f));pr=c;}return d;}
 case BEAD:return len((p-V(0,10.15f,0))*V(1,1.1f,1))-.68f;
 case RCAP:return rc(p,5.75f,9.0f,1.08f,.3f,.06f);
 case RCAPL:return rc(p,0,3.25f,1.08f,.3f,.06f);
 case RRING:return rc(p,5.42f,5.74f,1.02f,.05f,.05f);
 case RNECK:return rc(p,5.3f,6.35f,.74f,.12f,.05f);

 case TBASE:return pill(p,0,12.6f,3.0f,.05f,.85f);
 case TCAP:return pill(p,12.66f,21.5f,3.06f,2.45f,.05f);
 case TOPEN:{F d=pill(p,0,12.5f,3.0f,.06f,.85f);d=min(d,pill(p,12.2f,13.95f,2.74f,.05f,.05f));return max(d,-pill(p,1.f,16.f,2.52f,.05f,.6f));}
 case TCUP:{F d=pill(p,0,8.9f,3.06f,.08f,2.45f);return max(d,-pill(p,.22f,12.f,2.84f,.05f,2.3f));}
 case TBR:return smin(caps(p,V(-.95f,2,-.1f),V(-1.25f,15.2f,.1f),.30f),caps(p,V(-1.25f,15.4f,.1f),V(-1.30f,17.6f,.12f),.36f),.3f);
 case TBRH:return rbox(p-V(-1.29f,16.6f,.62f),V(.33f,1.05f,.36f),.08f)+.012f*sinf(p.x*26)*sinf(p.y*26);
 case TPASTE:{V q=p-V(.95f,9.4f,0);F t=cl((q.y+5)/10);return (rbox(q,V(1.12f,5.6f,mix(.85f,.10f,t)),.09f))*.8f;}
 case TPCAP:return rbox(p-V(.95f,15.2f,0),V(1.16f,.32f,.14f),.05f);
 case TWL:{F d=1e9;for(int i=0;i<3;i++){V q=p-V(i*.12f-.1f,.72f+i*1.32f,0);d=min(d,rbox(q,V(6.4f,.70f,4.3f),.62f));}return (d-.05f*fbm(p*5.f))*.8f;}
 case MKH:return min(caps(p,V(-1.1f,2,0),V(-1.5f,15.2f,.1f),.24f),caps(p,V(.15f,2,-.2f),V(.15f,16.6f,-.3f),.27f));
 case MKF:return min(caps(p,V(-1.5f,15.2f,.1f),V(-1.545f,16.5f,.11f),.33f),caps(p,V(.15f,16.6f,-.3f),V(.15f,18.1f,-.3f),.40f));
 case MKB:{V a=(p-V(-1.58f,17.5f,.12f))*V(1/.52f,1/1.25f,1/.45f),b=(p-V(.15f,19.4f,-.3f))*V(1/.80f,1/1.65f,1/.70f);return min((len(a)-1)*.45f,(len(b)-1)*.70f);}
 case PENC:{F d=caps(p,V(1.2f,2,.1f),V(1.62f,15.6f,.2f),.29f);return min(d,caps(p,V(1.62f,15.8f,.2f),V(1.65f,16.5f,.2f),.13f));}
 case RBALL:return len(p-V(0,6.42f,0))-.5f;}
 return 1e9;}
inline F vout(const Ves&v,V p){if(v.k==0){F s=1+.035f*(p.y-4)/4;F r=sqrtf(p.x*p.x+p.z*p.z)/s;return rbox2(r,p.y-(.42f+3.75f),3.62f,3.75f,.14f,1.15f)*.95f;}return rc(p,0,5.42f,1.02f,.22f,.28f);}
inline F vcav(const Ves&v,V p){if(v.k==0){F s=1+.035f*(p.y-4)/4;F r=sqrtf(p.x*p.x+p.z*p.z)/s;return rbox2(r,p.y-(2.0f+4.f),3.22f,4.f,.05f,1.25f)*.95f;}return rc(p,.52f,5.9f,.78f,.05f,.3f);}
int medium(V w){for(auto&v:ve){V d=w-v.bc;if(dot(d,d)>v.br*v.br)continue;V p=v.t.in(w);if(vout(v,p)<0){if(vcav(v,p)<0){return p.y<v.liq?2+(int)(&v-&ve[0])*2:0;}return 1;}}return 0;}
struct Hit{F t;int o;int ves;V n;};
inline bool bs(V c,F r,V o,V d,F&a,F&b){V m=o-c;F q=dot(m,d),e=dot(m,m)-r*r,D=q*q-e;if(D<0)return false;D=sqrtf(D);a=-q-D;b=-q+D;return b>0;}
Hit trace(V o,V d){Hit h{1e9f,-1,-1,V()};if(d.y<-1e-6f&&o.y>0){F t=-o.y/d.y;if(t<4000){h.t=t;h.o=-2;}}
 for(size_t i=0;i<ob.size();i++){F a,b;if(!bs(ob[i].bc,ob[i].br,o,d,a,b))continue;a=max(a,2e-3f);b=min(b,h.t);if(a>=b)continue;V lo=ob[i].t.in(o),ld=ob[i].t.dir(d);F t=a;
  F e0=sdf(ob[i],lo+ld*t);if(e0<0)continue; for(int k=0;k<220&&t<b;k++){F s=sdf(ob[i],lo+ld*t);if(s<7e-4f){h.t=t;h.o=i;h.ves=-1;break;}t+=s;}}
 for(size_t i=0;i<ve.size();i++){F a,b;if(!bs(ve[i].bc,ve[i].br,o,d,a,b))continue;a=max(a,2e-3f);b=min(b,h.t);if(a>=b)continue;V lo=ve[i].t.in(o),ld=ve[i].t.dir(d);F t=a;
  for(int k=0;k<200&&t<b;k++){V p=lo+ld*t;F so=vout(ve[i],p),sc=vcav(ve[i],p);F s=fabsf(so);if(so<.02f){s=min(s,fabsf(sc));if(sc<0)s=min(s,fabsf(p.y-ve[i].liq));}if(s<4e-4f){h.t=t;h.o=-3;h.ves=i;break;}t+=max(s,3e-4f);}}
 return h;}
V nob(const O&o,V w){V p=o.t.in(w);F e=2e-3f;V a(1,-1,-1),b(-1,-1,1),c(-1,1,-1),d(1,1,1);return nrm(o.t.out(nrm(a*sdf(o,p+a*e)+b*sdf(o,p+b*e)+c*sdf(o,p+c*e)+d*sdf(o,p+d*e))));}
F vsurf(const Ves&v,V p){F so=vout(v,p),sc=vcav(v,p),sl=p.y-v.liq;F a=fabsf(so),b=fabsf(sc),c=sc<0.001f?fabsf(sl):9;return a<=b&&a<=c?so:b<=c?sc:sl;}
V nve(const Ves&v,V w){V p=v.t.in(w);F so=fabsf(vout(v,p)),sc=fabsf(vcav(v,p)),sl=vcav(v,p)<.001f?fabsf(p.y-v.liq):9;int k=so<=sc&&so<=sl?0:sc<=sl?1:2;if(k==2)return v.t.out(V(0,1,0));
 auto f=[&](V q){return k==0?vout(v,q):vcav(v,q);};F e=2e-3f;V a(1,-1,-1),b(-1,-1,1),c(-1,1,-1),d(1,1,1);return nrm(v.t.out(nrm(a*f(p+a*e)+b*f(p+b*e)+c*f(p+c*e)+d*f(p+d*e))));}
// 攝影棚：左上大柔光箱、右側細長燈、暗的環境讓玻璃邊緣有線條
struct Lt{V d,u,v;F a,b;V c;};Lt LT[4];
void lights(){auto mk=[](V d,F a,F b,V c){d=nrm(d);V u=nrm(crs(V(0,1,0),d));return Lt{d,u,crs(d,u),a,b,c};};
 LT[0]=mk(V(-.95f,1.05f,.55f),.62f,.55f,V(6.2f,5.9f,5.4f));LT[1]=mk(V(1.25f,.55f,.35f),.13f,.62f,V(5.2f,5.0f,4.7f));LT[2]=mk(V(.15f,.95f,-1.0f),.7f,.22f,V(3.6f,3.5f,3.2f));LT[3]=mk(V(-.95f,.40f,1.0f),.045f,.60f,V(30.f,29.f,27.5f));}
F ENV=1;
inline V env(V d){F t=d.y*.5f+.5f;V c=mix(V(.42f,.37f,.29f),V(.56f,.55f,.53f),ss(.35f,1.f,t))*ENV;for(auto&l:LT){F z=dot(d,l.d);if(z<=0)continue;F x=fabsf(dot(d,l.u)/z)/l.a,y=fabsf(dot(d,l.v)/z)/l.b;if(x<1&&y<1)c=c+l.c*(ss(1.f,.86f,x)*ss(1.f,.86f,y));}return c;}
V sampL(const Lt&l,R&r,F&pdf){F x=(2*r()-1)*l.a,y=(2*r()-1)*l.b;V d=l.d+l.u*x+l.v*y;F L=len(d);pdf=L*L*L/(4*l.a*l.b);return d*(1/L);}
F pdfL(V d){F s=0;for(auto&l:LT){F z=dot(d,l.d);if(z<=0)continue;if(fabsf(dot(d,l.u)/z)<l.a&&fabsf(dot(d,l.v)/z)<l.b){F L=1/z;s+=L*L*L/(4*l.a*l.b);}}return s/4;}
void onb(V n,V&a,V&b){a=nrm(fabsf(n.x)>.5f?crs(V(0,1,0),n):crs(V(1,0,0),n));b=crs(n,a);}
V cosH(V n,R&r){F a=6.2831853f*r(),z=r();V u,v;onb(n,u,v);F s=sqrtf(z);return nrm(u*(cosf(a)*s)+v*(sinf(a)*s)+n*sqrtf(max(0.f,1-z)));}
struct M{V alb;F spec=0,rough=.3f;bool metal=false;};
V GR(.90f,.80f,.55f);
M shade(int id,V w,V&n){M m;if(id==-2){m.alb=GR;return m;}const O&o=ob[id];V p=o.t.in(w);
 auto bump=[&](auto f,F s){V g;F e=.004f;F h0=f(p);g.x=(f(p+V(e,0,0))-h0)/e;g.y=(f(p+V(0,e,0))-h0)/e;g.z=(f(p+V(0,0,e))-h0)/e;V ln=o.t.dir(n);ln=nrm(ln-(g-ln*dot(g,ln))*s);n=nrm(o.t.out(ln));};
 switch(o.mat){
 case WOOD:{V q=o.k==CBASE?V(p.y*1.25f+4,p.z*1.1f,p.x*.09f):o.k==LID?V(p.z*1.05f+5.f,p.y*1.3f,p.x*.13f):V(p.x*1.6f+3,p.z*1.6f,p.y*.13f);q=q+V(fbm(q*.8f)*1.7f,fbm(q*.8f+V(9))*1.7f,0);F r=sqrtf(q.x*q.x+q.y*q.y)*2.5f;F g=r-floorf(r);F ring=ss(0,.72f,g)*ss(1.f,.86f,g);F fine=noise(V(q.x*24,q.y*24,q.z*3));F big=fbm(q*V(.9f,.9f,1.5f)+V(2));
  V c=mix(V(.335f,.158f,.062f),V(.150f,.060f,.023f),ring*.62f);c=mix(c,V(.44f,.225f,.095f),ss(.45f,.75f,big)*.5f);c=c*(.80f+.36f*fine);m.alb=c;m.spec=.045f;m.rough=.26f;bump([&](V a){return noise(V(a.x*3,a.y*3,a.z*3)*(8.f))*.002f;},.7f);break;}
 case REED:{F f=noise(V(p.x*14,p.y*.9f,p.z*14));m.alb=mix(V(.055f,.042f,.033f),V(.125f,.094f,.070f),f);m.spec=.004f;m.rough=.5f;break;}
 case STONE:{F s=noise(p*9.f)>.80f?1:0;F f=fbm(p*2.f);m.alb=mix(V(.062f,.060f,.060f),V(.105f,.100f,.096f),f);if(noise(p*17.f+V(5))>.86f)m.alb=V(.21f,.185f,.155f);m.spec=.045f;m.rough=.34f;bump([&](V a){return fbm(a*4.f)*.03f;},.55f);(void)s;break;}
 case PAPER:{m.alb=V(.72f,.665f,.555f)*(.95f+.08f*fbm(p*6.f));bump([&](V a){F h=fbm(a*13.f)*.010f;for(int i=0;i<4;i++){F y=5.35f+i*.75f+.30f*sinf(a.x*.95f+i*.55f)+.10f*a.x;h-=.05f*ss(.07f,.02f,fabsf(a.y-y));}return h;},.9f);break;}
 case SLEEVE:{m.alb=o.col*(.86f+.12f*fbm(p*9.f));m.spec=.004f;m.rough=.5f;
  bump([&](V a){F h=fbm(a*15.f)*.008f;return h;},.9f);
  if(p.z>.1f&&o.a>0){F w=2.9f,hh=w*TX.h/max(1,TX.w);F t=TX.at((p.x+2.45f)/w,1-(p.y-1.02f)/hh);if(t>.5f){m.alb=V(.80f,.62f,.33f);m.spec=.25f;m.rough=.3f;}}break;}
 case LINEN:{F y=p.y-4.95f;F fx=p.x*15.5f,fy=y*15.5f;F slub=.5f+.5f*noise(V(p.x*15.5f,floorf(fy)*3.1f,0)*V(.18f,1,1));F slb2=noise(V(floorf(fx)*3.7f,y*2.8f,5));F wv=sinf(fx*3.14159f)*sinf(fy*3.14159f);
  F d=fdiag(p.x,y);int ly=(d<FL[0])+(d<FL[1])+(d<FL[2]);if(p.z<0)ly=1;const V LC[4]={V(.63f,.55f,.425f),V(.50f,.41f,.295f),V(.40f,.305f,.20f),V(.235f,.155f,.092f)};m.alb=LC[ly]*(.76f+.17f*slub+.17f*slb2+.05f*wv);for(F c:FL){F q=d-(c-.30f);if(fabsf(q)<.035f){F s=p.x*3.6f;if(s-floorf(s)<.62f)m.alb=V(.80f,.72f,.58f);}}
  bump([&](V a){F X=a.x*15.5f*3.14159f,Y=(a.y-4.95f)*15.5f*3.14159f;return .010f*(sinf(X)*sinf(Y)+.5f*fabsf(sinf(X))+.5f*fabsf(sinf(Y)));},.62f);break;}

 case PP:{m.alb=V(.74f,.73f,.70f);m.spec=.045f;m.rough=.36f;if((o.k==TBASE||o.k==TOPEN)&&fabsf(p.y-1.02f)<.02f)m.alb=V(.42f,.41f,.39f);
  if((o.k==TBASE||o.k==TOPEN)&&p.z>0){F w=.24f*TX.w/max(1,TX.h);if(TX.at((p.x+w/2)/w,1-(p.y-1.9f+.12f)/.24f)>.5f)m.alb=V(.33f,.32f,.305f);}break;}
 case TUBE:{m.alb=V(.50f,.62f,.52f);m.spec=.04f;m.rough=.3f;break;}case CAPM:m.alb=V(.86f,.84f,.79f);m.spec=.04f;break;
 case BRIS:m.alb=V(.88f,.87f,.83f)*(.8f+.25f*noise(V(p.x*30,p.y*30,2)));break;
 case TOWEL:{m.alb=V(.80f,.70f,.42f)*(.86f+.2f*fbm(p*11.f));if(o.a>0)m.alb=V(.74f,.72f,.67f)*(.88f+.18f*fbm(p*11.f));bump([&](V a){return fbm(a*16.f)*.07f;},.9f);break;}
 case PAINT:m.alb=p.y>15.5f&&o.k==PENC?V(.60f,.42f,.24f):V(.02f,.10f,.25f);m.spec=.04f;m.rough=.2f;break;
 case HAIR:m.alb=mix(V(.34f,.20f,.12f),V(.70f,.52f,.38f),cl((p.y-16.6f)/3.4f))*(.8f+.3f*noise(V(p.x*24,p.y*2,p.z*24)));break;
 case BRASS:m.alb=V(.80f,.56f,.25f);m.metal=true;m.rough=.2f;break;case STEEL:m.alb=V(.82f,.80f,.78f);m.metal=true;m.rough=.04f;break;
 case CORD:{F s=sinf(p.y*30+p.x*24+p.z*12);m.alb=V(.30f,.028f,.045f)*(.8f+.35f*s);break;}
 }return m;}
bool decal(const Ves&v,V p,V n){if(p.z<=0)return false;F r=v.k?1.02f:3.62f;F s=atan2f(p.x,p.z)*r;F w=v.k?1.5f:4.1f,yc=v.k?1.45f:3.0f;F hh=w*TX.h/max(1,TX.w);F t=TX.at((s+w/2)/w,1-(p.y-yc+hh/2)/hh);(void)n;return t>.5f;}
struct Out{V c,alb,n;F obj;F gr[3];};
struct Res{V c;V alb;V nn;bool obj;};
F GL0[3];
Res path(V o,V d,R&r,bool gonly=false){Res z{V(),V(),V(),false};V th(1);F pb=0;bool spec=true,feat=false;int med=0;
 for(int b=0;b<14;b++){Hit h=trace(o,d);if(b==0)z.obj=h.o>=0||h.o==-3;
  if(med>=1&&h.t<1e8f){V a=med==1?V(.012f,.007f,.010f):ve[(med-2)/2].abs;th=th*V(expf(-a.x*h.t),expf(-a.y*h.t),expf(-a.z*h.t));}
  if(h.o==-1){V L=env(d);F w=1;if(!spec){F pl=pdfL(d);w=pb/(pb+pl);}V a=th*L*w;F mx=max(a.x,max(a.y,a.z));if(b>0&&mx>7&&!(b==1))a=a*(7/mx);z.c=z.c+a;if(!feat){z.alb=V(1);z.nn=V();}return z;}
  V p=o+d*h.t;
  if(h.o==-3){const Ves&v=ve[h.ves];V n=nve(v,p);V lp=v.t.in(p);bool outer=fabsf(vout(v,lp))<.0016f;
   if(outer&&dot(d,n)<0&&decal(v,lp,n)){M m;m.alb=V(.90f,.87f,.79f);if(!feat){z.alb=m.alb;z.nn=n;feat=true;}V nd=cosH(n,r);// 印字：白墨
     th=th*m.alb;for(int q=0;q<1;q++){int i=min(3,(int)(r()*4));F pl;V ld=sampL(LT[i],r,pl);F c=dot(n,ld);if(c>0){pl=pdfL(ld);Hit s=trace(p+n*4e-3f,ld);if(s.o==-1){F pc=c/3.14159f;z.c=z.c+th*env(ld)*(pc/(pl+pc));}}}
     o=p+n*4e-3f;d=nd;pb=max(1e-4f,dot(n,nd))/3.14159f;spec=false;med=0;continue;}
   int m0=medium(p-d*2.5e-3f),m1=medium(p+d*2.5e-3f);if(m0==m1){o=p+d*2.6e-3f;med=m1;continue;}
   auto ior=[](int m){return m==0?1.f:m==1?1.52f:1.38f;};F e=ior(m0)/ior(m1);F c=dot(d,n);if(c>0){n=n*-1.f;}else c=-c;F k=1-e*e*(1-c*c);F fr=1;if(k>0){F ct=sqrtf(k);F rs=(ior(m0)*c-ior(m1)*ct)/(ior(m0)*c+ior(m1)*ct),rp=(ior(m1)*c-ior(m0)*ct)/(ior(m1)*c+ior(m0)*ct);fr=.5f*(rs*rs+rp*rp);}
   if(r()<fr){d=nrm(d+n*(2*c));o=p+n*2.6e-3f;med=m0;}else{V nd=nrm(d*e+n*(e*c-sqrtf(k)));o=p+nd*2.6e-3f-n*1e-3f;d=nd;med=m1;}
   spec=true;if(b==0){z.nn=n*.3f;}
   continue;}
  V n=h.o==-2?V(0,1,0):nob(ob[h.o],p);if(dot(n,d)>0)n=n*-1.f;V gn=n;M m=shade(h.o,p,n);if(dot(n,d)>-.02f)n=gn;
  if(!feat){z.alb=m.alb;z.nn=n;feat=true;}
  if(m.metal||m.spec>0){F c=max(0.f,-dot(n,d));F f0=m.metal?1:m.spec;F fr=m.metal?1:f0+(1-f0)*powf(1-c,5.f)*(1-m.rough);
   F ps=m.metal?1:max(fr,.22f);bool sp=r()<ps;if(!m.metal)th=th*(sp?fr/ps:(1-fr)/(1-ps));if(sp){V rd=d+n*(2*c);V u,v;onb(rd,u,v);F a=6.2832f*r(),s=m.rough*m.rough*1.1f*sqrtf(-logf(max(1e-6f,1-r()*.999f)));rd=nrm(rd+u*(cosf(a)*s)+v*(sinf(a)*s));if(dot(rd,gn)<=0)rd=nrm(rd-gn*(2*dot(rd,gn)));if(m.metal)th=th*m.alb;o=p+gn*4e-3f;d=rd;spec=true;if(b>1){F q=max(th.x,max(th.y,th.z));if(r()>q)return z;th=th*(1/q);}continue;}}
  th=th*m.alb;o=p+gn*4e-3f;
  {int i=min(3,(int)(r()*4));F pl;V ld=sampL(LT[i],r,pl);F c=dot(n,ld);if(c>0&&dot(gn,ld)>0){pl=pdfL(ld);F pc=c/3.14159f;Hit s;
    if(med==0||med==1||med>=2){s=trace(o,ld);if(s.o==-1&&med==0)z.c=z.c+th*env(ld)*(pc/(pl+pc));}}}
  V nd=cosH(n,r);pb=max(1e-4f,dot(n,nd))/3.14159f;if(dot(nd,gn)<=0)return z;d=nd;spec=false;
  if(b>2){F q=cl(max(th.x,max(th.y,th.z)),.05f,.95f);if(r()>q)return z;th=th*(1/q);}
 }return z;}
void addDiff(V o,F yaw){Xf t(o,yaw);ob.push_back({LID,WOOD,t,o+V(0,8.3f,0),4.1f});ob.push_back({REEDS,REED,t,o+V(0,11.5f,0),11.8f});ob.push_back({SAUCER,STONE,t,o+V(0,.4f,0),6.3f});
 Ves v{t,o+V(0,4.2f,0),5.7f,0,5.9f,V(.135f,.092f,.200f)};ve.push_back(v);}
void addCards(V o,F yaw){ob.push_back({CBASE,WOOD,Xf(o,yaw),o+V(0,.95f,0),5.6f});struct C{F x,z,y;V c;};C c[3]={{1.5f,-1.2f,1.75f,V(.185f,.010f,.024f)},{.15f,-.1f,1.1f,V(.42f,.215f,.040f)},{-1.25f,1.0f,.45f,V(.150f,.195f,.098f)}};
 for(auto&q:c){V lo(q.x,.9f+q.y*.55f,q.z);V w=Xf(V(),yaw).out(lo)+o;Xf t(w,yaw,-.10f);V bc=w+t.out(V(0,4.8f,0));ob.push_back({CARD,PAPER,Xf(w+t.out(V(.1f,.15f,0)),yaw,-.10f,-.0f),bc,5.6f});ob.push_back({CSLV,SLEEVE,t,bc,5.7f,1,q.c});}}
void addSach(V o,F yaw){Xf t(o,yaw,-.16f);V c=o+t.out(V(0,4.95f,0));ob.push_back({SACH,LINEN,t,c,7.1f});ob.push_back({SCORD,CORD,t,o+t.out(V(.3f,11.3f,0)),3.4f});ob.push_back({BEAD,WOOD,t,o+t.out(V(0,10.05f,0)),.75f});}
void addRoll(V o,F yaw){Xf t(o,yaw);V A(.46f,.32f,.70f);ob.push_back({RCAP,WOOD,t,o+V(0,7.4f,0),2.1f});ob.push_back({RRING,BRASS,t,o+V(0,5.6f,0),1.2f});ve.push_back({t,o+V(0,2.7f,0),3.1f,1,5.0f,A});}
void addRollL(V o,F yaw){Xf t(o+V(0,1.02f,0),yaw,.0f,-1.5708f);auto c=[&](F y){return t.o+t.out(V(0,y,0));};V A(.46f,.32f,.70f);ob.push_back({RNECK,STEEL,t,c(5.8f),1.1f});ob.push_back({RRING,BRASS,t,c(5.6f),1.2f});ob.push_back({RBALL,STEEL,t,c(6.42f),.55f});ve.push_back({t,c(2.7f),3.1f,1,9.f,A});}
void addCapL(V o,F yaw){Xf t(o+V(0,1.08f,0),yaw,0,-1.5708f);ob.push_back({RCAPL,WOOD,t,t.o+t.out(V(0,1.62f,0)),2.1f});}
void tb(V o,F yaw,int kind,F lift=0){V c=o+V(0,10.5f,0);Xf t(o,yaw);auto A=[&](int k,int m,F a=0){ob.push_back({k,m,t,c,12.6f,a});};
 if(kind==0){A(TBASE,PP);A(TCAP,PP);}if(kind==1||kind==3)A(TOPEN,PP);if(kind==1){A(TBR,WOOD);A(TBRH,BRIS);A(TPASTE,TUBE);A(TPCAP,CAPM);}if(kind==2)A(TCUP,PP);if(kind==3){A(MKH,WOOD);A(MKF,BRASS);A(MKB,HAIR);A(PENC,PAINT);}(void)lift;}
void twl(V o,F yaw){ob.push_back({TWL,TOWEL,Xf(o,yaw),o+V(0,2.2f,0),8.4f,1});}
int main(int c,char**a){string sc=a[1];int W=atoi(a[2]),H=atoi(a[3]),S=atoi(a[4]);{FILE*f=fopen("text.pgm","rb");if(f){int m;if(fscanf(f,"P5 %d %d %d",&TX.w,&TX.h,&m)==3){fgetc(f);TX.d.resize(TX.w*TX.h);if(fread(TX.d.data(),1,TX.d.size(),f)){}}fclose(f);}}
 lights();V tgt;F hw;F pit=.17f;
 if(sc=="diffuser"){addDiff(V(0,0,0),.0f);tgt=V(0,10.2f,0);hw=9.6f;}
 else if(sc=="cards"){addCards(V(0,0,0),-.30f);tgt=V(.4f,10.2f,0);hw=9.6f;}
 else if(sc=="sachet"){addSach(V(0,.05f,0),.36f);tgt=V(.3f,10.2f,0);hw=9.6f;}
 else if(sc=="roller"){addRoll(V(-2.6f,0,-1.2f),.15f);addRollL(V(-1.9f,0,2.6f),.30f);addCapL(V(1.5f,0,-1.6f),.42f);tgt=V(.9f,8.2f,0);hw=7.7f;}
 else if(sc[0]=='t'){GR=V(.50f,.49f,.47f);ENV=.42f;
  if(sc=="t-closed"){tb(V(0,0,0),-.35f,0);tgt=V(.3f,10.6f,0);hw=8.8f;}
  else if(sc=="t-open"){tb(V(0,0,0),-.35f,1);tgt=V(.3f,10.6f,0);hw=8.8f;}
  else if(sc=="t-cup"){tb(V(0,0,0),-.35f,2);tgt=V(.3f,10.6f,0);hw=8.8f;}
  else if(sc=="t-brush"){tb(V(0,0,0),-.35f,3);tgt=V(.3f,10.6f,0);hw=8.8f;}
  else if(sc=="t-wash"){tb(V(-4.0f,0,-.8f),-.3f,1);tb(V(4.2f,0,1.2f),.25f,2);tgt=V(.3f,10.6f,0);hw=11.5f;}
  else{tb(V(-9.2f,0,-.6f),-.35f,0);tb(V(-1.6f,0,.8f),-.25f,1);twl(V(9.0f,0,-1.6f),-.32f);tb(V(8.8f,4.12f,-1.6f),.35f,2);tgt=V(.4f,11.0f,0);hw=17.6f;pit=.15f;}}
 else{addCards(V(5.9f,0,-5.0f),-.24f);addDiff(V(-7.8f,0,-2.6f),0);addSach(V(14.6f,.05f,-.8f),-.30f);addRoll(V(.1f,0,3.0f),.1f);addRollL(V(5.0f,0,5.4f),.20f);{Xf t(V(2.9f,0,5.6f),.6f);ob.push_back({RCAPL,WOOD,t,V(2.9f,1.62f,5.6f),2.1f});}tgt=V(2.9f,8.9f,0);hw=18.6f;pit=.20f;}
 F D=95;V cf(0,-sinf(pit),-cosf(pit));V cam=tgt-cf*D;V rt(1,0,0),up=crs(rt,cf);F hh=hw*H/W;
 {R r{88172645463325252ULL};vector<O> so;so.swap(ob);vector<Ves> sv;sv.swap(ve);V s;int N=60000;for(int i=0;i<N;i++){Res q=path(cam,cf,r);s=s+q.c;}GL0[0]=s.x/N;GL0[1]=s.y/N;GL0[2]=s.z/N;so.swap(ob);sv.swap(ve);}
 vector<float> B((size_t)W*H*13);atomic<int> row(0);
 auto job=[&](int id){for(;;){int y=row++;if(y>=H)break;R r{(uint64_t)(y+1)*0x9E3779B97F4A7C15ULL+id};for(int i=0;i<8;i++)r();for(int x=0;x<W;x++){V C,A,N,G;int no=0;F l2=0;for(int s=0;s<S;s++){F u=((x+r())/W*2-1)*hw,v=(1-(y+r())/H*2)*hh;V p=tgt+rt*u+up*v;V d=nrm(p-cam);Res q=path(cam,d,r);if(!(q.c.x==q.c.x))continue;if(q.obj){V k=q.c;F mx=max(k.x,max(k.y,k.z));if(mx>12)k=k*(12/mx);C=C+k;A=A+q.alb;N=N+q.nn;no++;l2+=dot(k,k);}else G=G+V(q.c.x/GL0[0],q.c.y/GL0[1],q.c.z/GL0[2]);}
   float*o=&B[((size_t)y*W+x)*13];F i=no?1.f/no:0;int ng=S-no;F g=ng?1.f/ng:0;o[0]=C.x*i;o[1]=C.y*i;o[2]=C.z*i;o[3]=A.x*i;o[4]=A.y*i;o[5]=A.z*i;o[6]=N.x*i;o[7]=N.y*i;o[8]=N.z*i;o[9]=(F)no/S;o[10]=ng?G.x*g:1;o[11]=ng?G.y*g:1;o[12]=ng?G.z*g:1;}
  if(y%50==0)fprintf(stderr,"%d ",y);}};
 vector<thread> T;for(int i=0;i<2;i++)T.emplace_back(job,i);for(auto&t:T)t.join();
 FILE*f=fopen(a[5],"wb");int hd[2]={W,H};fwrite(hd,4,2,f);fwrite(B.data(),4,B.size(),f);fclose(f);}
