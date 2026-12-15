// Grande Prêmio do Pastel — kart physics and race referee. Deterministic fixed 60 Hz.
#include <array>
#include <algorithm>
#include <vector>
#include <cmath>
#include <random>
#include <fstream>
#include <cstdio>
#include <cassert>
#include <cstdint>
using namespace std;
constexpr int N=10,L=3034,F=60;
constexpr double dt=1./F,PI=3.14159265358979323846;
template<class T> inline T sq(T x){return x*x;}
inline double clampd(double x,double a,double b){return max(a,min(b,x));}
inline double smooth(double x){x=clampd(x,0,1);return x*x*(3-2*x);}
inline double pulse(double x,double a,double b,double c,double d){return smooth((x-a)/(b-a))*smooth((d-x)/(d-c));}
inline int m(int i){return (i+L*20)%L;}
struct Road {double x,z,y,grade,bank,angle,k,left,right;};
static Road road[L];
enum Rules{PEDAGIO,ESTILINGUE,NEVE,PULA,ECO,FAIXA,VOLANTE,ROUBO,PLUMA,IMPOSTO,MOLAS,RETORNO};
enum Pace{ECO1,NORMAL,ATTACK,YIELD};
enum Lane{FREE,LEFT,CENTER,RIGHT,MARKET};
enum Manoeuvre{DRAFT,BLOCK,NITRO,HOP,SHIELD};
enum Events{BUMP,WALL,JUMP,LAND,SPIN,BOOST,CUT,DRAG,SLIP,TURN,LEECH,LEAP,GOAL,PAD,TAX,LAUNCH,CONE,SAVE,LAP,CATCHUP};
struct Event{int frame,k,i,j;double a,b;};
struct Kart {
 double s=0,d=0,v=0,vy=0,lat=0,h=0,yaw=0,tilt=0,pitch=0,slip=0;
 double lastax=0,lastay=0,rpm=0,angle=0,slide=0,miles=0,spin=0,rot=0,airtime=0;
 int p=NORMAL,l=FREE,o=DRAFT,rank=0,bump=0,wall=0,boost=0,nitro=1,inv=0,hit=0,coast=0,last=0,launch=0;
 int drift=0,target=-1,tt=0,shield=0,pad=0,air=0,invGate=-1,market=-1,trigger=0,hop=0,tax=0,leech=0;
 int protect=0,spinCool=0,credit=0,lap=0;double finish=-1,pace=0,stun=0,steal=0,aim=0,wander=0;
 double drive=0,load=0,desired=0,tread=1;
};
struct Race{
 int taxed=-1,tail=-1,taxUntil=0,tailUntil=0;int frame=0,phase=0,nrules=0,mask=0,orders[N],checkpoint=0,seed;bool rec;
 array<Kart,N> K;
 vector<Event> events;
 vector<float> samples;
 mt19937 rng;
 double noise(){return double(rng())/(4294967296.)*2-1;}
 bool active(int r)const{return mask&(1<<r);}
 void log(int k,int i,int j=-1,double a=0,double b=0){events.push_back({frame,k,i,j,a,b});}
 Race(int sd,int record):seed(sd),rec(record),rng(sd){
  for(int i=0;i<N;i++)orders[i]=i;
  shuffle(orders,orders+N,rng);
  for(int j=0;j<N;j++){
   Kart &q=K[orders[j]];q.rank=j;q.s=-3.8-5.0*(j/2)-.88*(j%2);q.d=(j%2?1:-1)*2.47;
   q.launch=int(5+4.*noise());q.aim=q.d;q.wander=noise();q.pace=noise()*.17;
  }
 }
 void order(){
  sort(orders,orders+N,[&](int i,int j){if(K[i].finish>=0||K[j].finish>=0){if(K[i].finish<0)return false;if(K[j].finish<0)return true;return K[i].finish<K[j].finish;}return K[i].s>K[j].s||(K[i].s==K[j].s&&i<j);});
  for(int j=0;j<N;j++)K[orders[j]].rank=j;
 }
 void apply(int *dec,int change){
  if(change>=0){
   taxed=tail=-1;assert(!active(change));mask|=1<<change;nrules++;
  }
  for(int i=0;i<N;i++){
   Kart &q=K[i];q.p=dec[3*i];q.l=dec[3*i+1];q.o=dec[3*i+2];
   q.credit=1;q.hop=1;q.shield=q.o==SHIELD;q.target=-1;q.tt=0;
   if(phase%3==0)q.nitro=active(ECO)?2:1;
   q.protect=0;
   if(q.o==NITRO&&q.nitro>0)q.trigger=1;else q.trigger=0;
  }
  phase++;
 }
 void think(int i){
  Kart &q=K[i];int s=m(int(floor(q.s)));
  q.wander=.55*q.wander+.45*noise();
  q.pace=.74*q.pace+noise()*.26;
  double ax=(q.p==ATTACK?13.5:q.p==ECO1?9.6:11.45);
  bool ice=active(NEVE);
  double grip=(ice?.73:1.);
  // curvature ahead in m^-1. Braking estimate sampled through the next bend.
  double vmax=36.,curve=0;
  for(int b=0;b<=96;b+=4){
   const auto &rr=road[(s+b)%L];

   double vmin=sqrt(ax*(.88+.12*grip)/max(.0001,abs(rr.k))+2*8.8*max(0,b-4));
   vmax=min(vmax,vmin);if(b>=8&&b<31)curve+=rr.k*.1666667;
  }
  if(q.p==ECO1)vmax=min(vmax,32.0);
  if(q.p==ATTACK)vmax=min(38.1,vmax+1.35);
  if(q.p==YIELD)vmax=min(vmax,24.+min(11.,max(0.,K[orders[0]].s-q.s-52)*.22));
  // Energy conservation yields better corner exit and steadier tires.
  double behind=K[orders[0]].s-q.s;
  double tow=min(1.,max(0.,behind-10.)/135.);
  if(q.p!=YIELD)vmax+=tow*1.15;
  q.drive=vmax+q.pace*1.;
  double center=clampd(curve*368.,-4.2,4.2);
  double base=(q.l==LEFT?-4.8:q.l==RIGHT?4.8:0);
  double bias=(q.l==FREE||q.l==MARKET?.78:.33);
  double lane=(1.-bias)*base+bias*center+q.wander*.84;
  double shortCut=pulse(s,2128,2254,2385,2511);
  if(q.l==MARKET)lane+=(15.75+q.wander*1.2-lane)*shortCut;
  int leader=-1,chaser=-1;double ahead=41.,rear=18.;
  for(int j=0;j<N;j++){
   if(j==i)continue;auto &t=K[j];double dx=t.s-q.s;
   if(dx>0&&dx<ahead&&t.finish<0){leader=j;ahead=dx;}
   if(dx<0&&-dx<rear&&t.finish<0){chaser=j;rear=-dx;}
  }
  if(q.o==DRAFT&&leader>=0&&ahead>6.5&&ahead<39&&shortCut<.2)
   lane=.18*lane+.82*K[leader].d;
  if(q.o==BLOCK&&chaser>=0&&rear>2.2&&rear<14&&shortCut<.2)
   lane=.12*lane+.88*K[chaser].d;
  if(q.l==MARKET&&shortCut>.1)lane=clampd(lane,-5.7,17.8);
  else if(leader>=0&&ahead<7.5&&abs(K[leader].d-q.d)<2.7&&q.v>K[leader].v-1.2&&q.o!=BLOCK){
   if(q.target!=leader||q.tt<=0){
    q.target=leader;q.tt=60;
    q.last=q.d>K[leader].d?1:-1;
    if(K[leader].d>3.3)q.last=-1;
    if(K[leader].d<-3.3)q.last=1;
   }
   lane=K[leader].d+q.last*3.25;
  }
  if(frame<85)lane=q.d+.25*(lane-q.d);
  q.aim=clampd(lane,-6.0,q.l==MARKET?17.75:6.0);
  if(leader>=0&&ahead<8&&abs(K[leader].d-q.d)<2.0&&q.o==HOP&&q.hop&&q.h<.001&&q.v>16&&q.v>K[leader].v-.3&&q.spin<=0){
   q.vy=7.35;q.h=.025;q.air=1;q.airtime=0;q.hop=0;log(JUMP,i,leader,q.v,1);
  }
  if(q.trigger&&q.v>19&&abs(curve)<.009&&vmax>30.&&q.boost<=0&&q.spin<=0){
   q.boost=159;q.nitro--;q.trigger=0;log(BOOST,i,-1,q.v,0);
  }
 }
 void advance(int i){
  Kart &q=K[i];int s=m(int(floor(q.s)));const Road &r=road[s];int rank=q.rank;
  if(q.finish>=0){q.v+=(31.-q.v)*.012;q.lat*=.97;q.d=clampd(q.d+q.lat*dt,-6.,6);q.yaw*=.96;q.pitch*=.96;q.tilt*=.96;q.h=max(0.,q.h+dt*(q.vy-=dt*9.81));q.s+=q.v*dt;q.miles+=q.v*dt;return;}
  if(q.launch>frame)return;
  auto timer=[](int& n){if(n>0)n--;};
  timer(q.bump);timer(q.wall);timer(q.tt);timer(q.spinCool);timer(q.inv);timer(q.hit);timer(q.pad);timer(q.tax);timer(q.leech);timer(q.boost);
  double into=K[orders[0]].s-q.s;
  double pull=clampd((into-12)/135.,0,1);
  double desired=q.drive;
  bool last=active(ESTILINGUE)&&i==tail;
  if(last&&q.protect==0)log(CATCHUP,i,-1,q.v,0);
  q.protect=last;
  bool draft=false;
  for(int j=0;j<N;j++)if(j!=i){
   Kart &b=K[j];double z=b.s-q.s;
   if(z>2.7&&z<25&&abs(b.d-q.d)<1.88&&b.v>15&&abs(q.h-b.h)<1&&b.finish<0){draft=true;break;}
  }
  q.coast=draft;
  if(active(FAIXA)&&q.d<-2.75&&abs(r.k)<.007)desired*=1.1;
  if(draft)desired+=q.o==DRAFT?3.4:1.6;
  if(last)desired+=7.7;
  
  if(q.boost>0)desired+=q.boost>57?10.5:10.5*double(q.boost)/57;
  if(q.leech>0)desired+=6;
  if(q.hit>0)desired*=.65;
  if(active(PEDAGIO)&&i==taxed&&frame<taxUntil-540)desired=min(desired,25.);
  if(active(IMPOSTO)&&frame%(F*20)==0&&rank<3&&frame>0){q.tax=60;log(TAX,i,-1,q.v);}
  if(q.tax>0)desired=max(10.,q.v-11.);
  if(frame<168&&q.p!=YIELD)desired=max(31.,desired);
  if(phase>0&&(frame+i*3)%9==0)think(i);
  if(q.spin>0)desired=5;
  double traction=active(NEVE)?.74:1.;
  double accelPos=(q.p==ATTACK?10.85:q.p==ECO1?8.9:9.85)+pull*2.9+(q.boost>0?4:0)+(draft?1.9:0)+(last?5:0);
  double tire=q.tread;
  double braking=(q.p==ATTACK?10.3:12.)*sqrt(traction)*tire;
  double ax=clampd((desired-q.v)*1.83,-braking,accelPos)-r.grade*9.81;
  if(q.tax>0)ax=-11.;
  double steer=clampd((q.aim-q.d)*5.6-3.6*q.lat,-16.,16.);
  double ap=q.v*q.v*r.k/max(.54,1-r.k*q.d);
  double grip=(q.p==ATTACK?16.75:q.p==ECO1?17.65:17.20)*traction*tire;
  int gate=(s>=506&&s<576)?0:(s>=2196&&s<2250)?1:(s>=2560&&s<2610)?2:-1;
  if(active(VOLANTE)&&gate>=0&&q.invGate!=gate+10*q.lap){q.invGate=gate+10*q.lap;q.inv=39;log(TURN,i,gate,q.v);}
  double wheel=steer+ap+9.81*r.bank;
  if(q.inv>0)wheel=-wheel;
  if(q.spin>0)wheel=ap-2*q.lat;
  double tireAccel=clampd(wheel,-grip,grip);
  double lateral=tireAccel-ap-9.81*r.bank;
  if(q.h>0) {lateral=-ap;ax=-r.grade*9.81-0.3;}
  if(q.spin>0){q.spin=max(0.,q.spin-dt);q.rot=2*PI*smooth(1-q.spin/1.06)*(q.last>=0?1:-1);}
  else q.rot=0;
  double overflow=max(0.,abs(wheel)-grip);
  double skid=clampd(overflow*.11+max(0.,abs(tireAccel)-10.5)*.11,0.,1.);
  q.slip+=(skid-q.slip)*dt*9;
  if(q.slip>.43&&q.h<=0)ax-=q.slip*2.4;
  if(q.p==ATTACK)q.tread=max(.83,q.tread-.00065*dt*(1+3*q.slip));
  if(q.p==ECO1)q.tread=min(1.,q.tread+.0038*dt);
  if(q.h<=0&&s>2195&&s<2460&&q.d>8.15){
   // stalls in the market leave a narrow high-risk shortcut
   ax-=2.6;
   if(q.market!=q.lap){q.market=q.lap;log(CUT,i,-1,q.d,q.v);}
  }
  q.v=clampd(q.v+ax*dt,0.,55.);
  q.lat=clampd(q.lat+lateral*dt,-17.,17.);
  q.d+=q.lat*dt;
  double prev=q.s;double ds=max(0.,q.v*dt/max(.51,1.-q.d*r.k));
  q.s+=ds;
  q.miles+=q.v*dt;
  if(q.h>0){
   q.vy-=(active(PLUMA)?3.924:9.81)*dt;
   q.airtime+=dt;q.h+=q.vy*dt;
   if(q.h<=0){
    q.h=0;q.vy=0;log(LAND,i,q.air,q.v,q.lat);
    if(active(PLUMA)&&abs(q.lat)>7.5&&q.spinCool==0){flip(i,-1);q.v*=.73;}
    else if(q.air==2&&active(PULA)&&abs(q.lat)<5.5)q.boost=max(q.boost,58);
    q.air=0;
   }
  }
  if(q.d>r.right-1.09||q.d<r.left+1.09){
   double sign=q.d>0?1:-1;double hard=max(0.,sign*q.lat);
   q.d=clampd(q.d,r.left+1.09,r.right-1.09);q.lat=-sign*(hard*.33+.25);
   if(q.wall<=0&&hard>1.7){
    bool isActive=active(RETORNO)&&q.credit;
    log(WALL,i,int(sign),hard,isActive);
    if(isActive){q.boost=max(q.boost,112);q.credit=0;}
    else if(q.shield){q.shield=0;log(SAVE,i);q.v*=.98;}
    else{
     q.v*=max(.63,.985-hard*.022);
     if(hard>10.65&&q.spinCool<=0){flip(i,-1);}
    }
    q.wall=53;
   }
  }
  int after=m(int(floor(q.s)));
  if(after!=s&&after>=s){
   auto crossing=[&](int z){return s<z&&after>=z;};
   if(crossing(2303)||crossing(2382)){
    double gate=crossing(2303)?12.85:17.55;
    if(abs(q.d-gate)<1.83&&q.h<1.4){
     log(CONE,i,after,q.d,q.v);
     if(q.shield){log(SAVE,i);q.shield=0;}else{q.v*=.61;q.lat+=q.d>gate?4.5:-4.5;}
    }
   }
   if((crossing(810)||crossing(2110))&&active(PULA)&&q.h<=0&&q.v>9){
    q.air=2;q.h=.025;q.vy=clampd(q.v*.185,3.6,8.3);q.airtime=0;log(JUMP,i,-1,q.v,2);
   }
   if(crossing(1258)&&q.h<=0&&q.v>24){
    q.air=3;q.h=.025;q.vy=clampd(q.v*.15,2.7,7.9);q.airtime=0;log(JUMP,i,-1,q.v,3);
   }
   if(((crossing(121)&&q.d>2.4)||(crossing(765)&&q.d< -2.4)||(crossing(1585)&&abs(q.d)<2.2)||(crossing(2805)&&q.d>2.4))&&q.h<.12&&q.pad<=0){
    q.boost=max(q.boost,86);q.pad=128;log(PAD,i,-1,q.d,q.v);
   }
  }
  if(int(floor(q.s/L))>q.lap&&q.s>=L){
   q.lap++;log(LAP,i,q.lap,q.v,0.);
   if(q.lap>=6){q.finish=frame*dt+dt*(6*L-prev)/max(1e-5,ds);log(GOAL,i,-1,q.finish,q.v);}
  }
  q.yaw+=dt*6.9*(clampd(atan2(q.lat,max(8.,q.v))+.15*q.slip*(wheel>0?1:-1)+tireAccel*.007,-.64,.64)-q.yaw);
  q.tilt+=dt*7.*(clampd(-tireAccel*.007,-.11,.11)-q.tilt);
  q.pitch+=dt*7.*((q.h>.01?atan2(q.vy,max(12.,q.v)):ax*.005)-q.pitch);
  q.lastax=ax;q.lastay=tireAccel;
 }
 void flip(int i,int j){
  auto &q=K[i];q.spin=1.06;q.spinCool=270;log(SPIN,i,j,q.v,q.lat);
 }
 void hit(int i,int j){
  Kart &a=K[i],&b=K[j];if(a.finish>=0||b.finish>=0)return;
  if(abs(a.s-b.s)>9.5||abs(a.d-b.d)>2.32||abs(a.h-b.h)>1.54)return;
  double ratio=1-road[m(int(.5*(a.s+b.s)))].k*.5*(a.d+b.d);
  double ds=(b.s-a.s)*ratio,dy=b.d-a.d;
  // Equal-mass capsules with rounded noses, along the moving track frame
  double nx=copysign(max(0.,abs(ds)-1.71),ds),ny=dy;
  double gap=hypot(nx,ny);
  if(gap>=2.09)return;
  if(gap<1e-6){ny=1;nx=0;}else{nx/=gap;ny/=gap;}
  double overlap=2.091-gap;
  a.d-=ny*overlap*.5;b.d+=ny*overlap*.5;
  double beforeA=a.s,beforeB=b.s;
  a.s-=nx*overlap*.5/ratio;b.s+=nx*overlap*.5/ratio;
  if(a.s>=(a.lap+1)*L)a.s=beforeA;
  if(b.s>=(b.lap+1)*L)b.s=beforeB;
  double speed=(a.v-b.v)*nx+(a.lat-b.lat)*ny;
  if(speed<0)return;
  double impulse=min(18.,speed*(active(MOLAS)?.97:.63));
  double wa=a.shield?.24:b.shield?1.76:1.;
  double wb=2-wa;
  a.v=clampd(a.v-nx*impulse*wa,0.,55.);b.v=clampd(b.v+nx*impulse*wb,0.,55.);
  a.lat-=ny*impulse*wa;b.lat+=ny*impulse*wb;
  if((a.bump<=0||b.bump<=0)&&speed>1.58){
   log(BUMP,i,j,speed,nx);
   if(active(MOLAS)){double sign=dy<0?-1:1;a.lat-=sign*4.5*wa;b.lat+=sign*4.5*wb;}
   if(a.shield){a.shield=0;log(SAVE,i,j);}
   if(b.shield){b.shield=0;log(SAVE,j,i);}
   if(active(ROUBO)&&abs(nx)>.44){
    int back=ds>0?i:j,front=ds>0?j:i;
    K[back].leech=94;K[front].hit=44;log(LEECH,back,front);
   }
   if(speed>9.2&&abs(nx)<.66&&wa==1){
    int spinny=abs(a.lat)>abs(b.lat)?i:j;
    if(K[spinny].spinCool==0)flip(spinny,spinny==i?j:i);
   }
   a.bump=b.bump=33;
  }
 }
 void record(){
  if(!rec)return;
  for(auto&q:K){
   for(double x:{q.s,q.d,q.v,q.lat,q.h,q.vy,q.yaw,q.tilt,q.pitch,q.rot,q.miles,q.slip,double(q.boost),double(q.rank),double(q.coast),double(q.shield),double(q.inv),double(q.tax),double(q.leech),double(q.air),q.finish,double(q.protect+2*(active(PEDAGIO)&&taxed==int(&q-&K[0])&&frame<taxUntil-540)),q.tread,double(q.nitro)})
    samples.push_back(float(x));
  }
 }
 void step(){
  if(frame>=taxUntil||taxed<0){taxed=orders[0];taxUntil=frame+720;if(active(PEDAGIO))log(DRAG,taxed,-1,K[taxed].v);}
  if(frame>=tailUntil||tail<0){tail=orders[9];tailUntil=frame+120;}
  for(int i=0;i<N;i++)advance(i);
  for(int k=0;k<3;k++)for(int i=0;i<N;i++)for(int j=0;j<i;j++)hit(i,j);
  frame++;order();if(frame%3==0)record();
 }
 void run(int* dec,int change){
  apply(dec,change);if(frame==0){for(int i=0;i<N;i++)think(i);record();}
  double target=(phase/3)*L+(phase%3==0?0:phase%3==1?990:2010);
  int old=frame;
  while(frame-old<250*60){
   step();
   if(phase<18 && K[orders[0]].s>=target)break;
   if(phase==18&&K[orders[N-1]].finish>0&&frame%3==0)break;
  }
 }
};
extern "C" {
void load(){ifstream f("course.bin",ios::binary);f.read((char*)road,sizeof(road));assert(f);}
Race* create(int seed,int rec){return new Race(seed,rec);}
void destroy(Race* r){delete r;}
void run(Race*r,int*dec,int change){r->run(dec,change);}
int current(Race*r){return r->frame;}
int ne(Race*r){return r->events.size();}
int ns(Race*r){return r->samples.size();}
Event *ev(Race*r){return r->events.data();}
float *data(Race*r){return r->samples.data();}
void getstate(Race*r,double *p){
 for(auto&q:r->K){
  *p++=q.s;*p++=q.d;*p++=q.v;*p++=q.rank;*p++=q.h;*p++=q.nitro;*p++=q.finish;*p++=q.tread;*p++=q.slip;
 }
}
}
