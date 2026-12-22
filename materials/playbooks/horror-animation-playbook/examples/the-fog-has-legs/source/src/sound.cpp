// Synthesized Foley. Timeline cues are seconds in the original twenty-second take.
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <algorithm>
#include <vector>
#include <random>
using namespace std;
constexpr double rate=48000,twopi=M_PI*2;
double sec=20,stretch=1;
mt19937 rng(70312);
double randomRange(double a,double b){return a+(b-a)*double(rng())/4294967296.;}
double pulse(double t,double center,double width){double d=(t-center)/width;return exp(-d*d);}
double gate(double t,double a,double release){return t>0?(1.-exp(-t/a))*exp(-t/release):0;}
double ease(double a,double b,double t){double x=clamp((t-a)/(b-a),0.,1.);return x*x*(3-2*x);}
struct Stereo{double l=0,r=0;};
vector<Stereo> mix;
struct Band{
 // Ring a damped resonator with a noise stream. Normalize the response for unit RMS.
 double y=0,x=0,c,d,gain;
 Band(double hz,double width){
    double q=exp(-M_PI*width/rate),theta=twopi*hz/rate;
    c=2*q*cos(theta);d=q*q;
    gain=sqrt(3*(1-d)*((1+d)*(1+d)-c*c)/(1+d));
 }
 double operator()(){double r=c*y-d*x+gain*randomRange(-1,1);x=y;y=r;return r;}
};
void pan(int i,double val,double pos){
 if(i<0||i>=int(mix.size()))return;
 mix[i].l+=val*sqrt(.5-.47*pos);mix[i].r+=val*sqrt(.5+.47*pos);
}
template<class F>void event(double onset,double length,F func){
 int start=round(onset*rate*stretch),end=min(int(mix.size()),int(start+length*rate*stretch));
 for(int i=start;i<end;i++)func(i,(i-start)/(rate*stretch));
}
void tap(double at,double level,double pos,double freq,double decay){
 double phase=0;
 event(at,decay*5,[&](int i,double t){
   phase+=twopi*freq*(1.+.021*exp(-198*t))/rate;
   double v=sin(phase)+.38*sin(1.627*phase)+.18*sin(phase*2.97);
   pan(i,v*gate(t,.0006,decay)*level,pos);
 });
}
void air(){
 for(int j=0;j<2;j++){
   Band storm(107,149),leaf(338,451),rain(2320,2400),whine(794,8),air(5600,3400);
   event(0,20,[&](int i,double t){
     double gust=.81+.18*sin(t*1.71+j)+.13*sin(3.5*t+2*j)+.31*ease(7,16,t);
     double bed=.016*storm()+.008*leaf()+.004*rain()+.0028*air()+.00091*whine();
     pan(i,bed*gust,(j?1:-1)*.84);
   });
 }
 // An electrical fixture, a gutter drip, and intermittent air against the phone.
 event(0,20,[&](int i,double t){
   double p=twopi*50*i/rate;
   double circuit=1-.91*pulse(t,16.16,.056)-.91*pulse(t,16.34,.056);
   double buzz=.8+.2*sin(9*t+sin(4*t));
   pan(i,circuit*buzz*(.007*sin(2*p)+.003*sin(8*p+.24*sin(p*2))+.0017*sin(16*p)),-.57);
   pan(i,(.005*sin(p*2)+.0017*sin(p*6+.8*sin(t))+.0014*sin(10*p))*(1.-.7*ease(6,13,t)),-.63);
 });
 for(int i=0;i<34;i++){
   double t=randomRange(0,20);
   tap(t,randomRange(.0007,.009),randomRange(-1,1),randomRange(700,4100),randomRange(.003,.017));
 }
 for(double t:{.55,1.69,4.24,6.79,8.76,12.78,13.72,15.59,16.54}){
   Band cloth(540,570),hiss(2740,3200),mic(79,69);
   double v=t<7?.46:1;
   event(t,.8,[&](int i,double k){
       pan(i,(.022*cloth()+.011*hiss()+.027*mic())*pulse(k,.135,.082)*v,-.19);
   });
 }
}
void strike(double at,double level,double pos){
 Band bass(48,21),thunder(98,68),gravel(423,513),snap(1900,2100);
 double phase=0;
 event(at,4.6,[&](int i,double t){
    phase+=twopi*(29+43*exp(-13*t)+6*exp(-3*t))/rate;
    double shock=(.39*sin(phase)+.12*sin(phase*2.16)+.19*bass())*gate(t,.023,1.06);
    double echo=.093*thunder()*(gate(t,.012,.72)+.47*gate(t-.14,.027,.68));
    double crunch=(.089*gravel()+.042*snap())*gate(t,.004,.098);
    pan(i,(shock+echo+crunch)*level,pos);
 });
 for(int j=0;j<29;j++){
    double dt=randomRange(.034,1.32);
    tap(at+dt,level*.031*exp(-dt*2.24),randomRange(-.8,.8),randomRange(340,2650),randomRange(.012,.058));
 }
 // Loose steel rings back after the pressure wave.
 for(int j=0;j<5;j++){
   double hz[]={296,513,891,1390,2217};double phase=randomRange(0,4);
   event(at+.05,2.6,[&](int i,double t){
     phase+=twopi*hz[j]*(1+.005*sin(81*t))/rate;
     double chatter=pow(.5+.5*cos(96*t+1.3*sin(16*t)),3);
     pan(i,level*(.018/(1+.5*j))*sin(phase)*(.35+.65*chatter)*gate(t,.014,.64),-.61);
   });
 }
}
void mantle(double start,double end,double volume,double pitch,double travel){
 Band rush(123,73),reed(215,31),inhale(618,302),low(42,26),grain(1490,920);
 double p=0;
 event(start,end-start,[&](int i,double t){
   double s=t/(end-start);
   double env=ease(0,.43,s)*(1-ease(.55,1,s))*(.83+.1*sin(6*t+sin(7*t))+.04*sin(37*t));
   double hz=pitch*(1+.133*sin(t*1.51)+.008*sin(16*t)-.24*s);
   p+=twopi*hz/rate;
   double core=sin(p)+.52*sin(p*1.993+.44*sin(3*t))+.39*sin(p*3.02)+.18*sin(p*5.09);
   double flutter=pow(.5+.5*sin(p*.123+1.54*sin(7*t)),3);
   double tissue=(.077*reed()+.089*rush()+.045*inhale()+.018*grain())*(.75+.37*flutter);
   pan(i,volume*env*(.129*core+tissue+.148*low()),travel*(1-2*s));
 });
}
int main(int argc,char**argv){
 if(argc>1)sec=atof(argv[1]);stretch=sec/20.;
 mix.resize(llround(rate*sec));air();
 mantle(.02,5.61,.51,47,.47);mantle(5.06,9.19,.52,41,-.37);
 mantle(8.83,13.36,.73,46,.72);mantle(11.76,17.52,.85,38,.8);
 mantle(17.24,22.05,.94,58,.32);
 strike(8.31,1.07,.31);strike(11.78,.24,-.21);strike(13.10,.79,.72);strike(18.89,.98,-.48);
 // Strain in a tensioned cable and a slowly closing band of air.
 for(int k=0;k<3;k++){
    double phase=0,beat=0;
    Band hiss(381,75),wire(735,37);
    double times[]={.37,9.41,16.81};
    event(times[k],5.12,[&](int i,double t){
       double x=t/5.12, e=pulse(x,.53,.234)*ease(0,.12,x)*ease(1.,.85,x);
       double pitch=(k==2?150:114)+31*sin(x*4.4-.31)+.76*sin(22*t)+2.2*sin(5.5*t+k);
       phase+=twopi*pitch/rate;beat+=twopi*(pitch*1.026+.91*sin(11*t))/rate;
       double groan=.54*sin(phase)+.26*sin(beat)+.3*sin(1.974*phase)+.18*sin(3.02*beat);
       pan(i,e*(k==2?1.:.52)*(.116*groan+.017*hiss()+.009*wire()),.48*sin(4*x));
    });
 }
 Band wind(66,66),flap(246,165),sigh(970,740),whistle(382,17);
 event(0,20,[&](int i,double t){
    double fly=pulse(t,15.23,1.18),mouth=ease(17.78,20.35,t);
    pan(i,(.123*wind()+.056*flap()+.028*sigh())*(fly+mouth*.72),.72-1.52*ease(14,16.38,t));
    pan(i,.044*whistle()*mouth,.13);
 });
 for(double a:{8.38,8.54,13.23,16.16,16.34}){
   tap(a,.027,-.39,1210,.013);tap(a+.023,.012,-.27,2430,.019);
 }
 // Deep shudder couples into a higher, phone-audible resonant rail.
 for(double at:{.37,8.34,13.15,15.49,18.93}){
    double volume=at<1?.37:at>15&&at<16?.54:1.;
    Band tie(79,12),body(36,9),cable(474,16),edge(1328,110);
    event(at,2.71,[&](int i,double t){
      double pressure=gate(t,.072,.73),rattle=gate(t-.076,.021,.401);
      pan(i,volume*pressure*(.108*body()+.059*tie()),.18);
      pan(i,volume*rattle*(.039*cable()+.013*edge())*pow(.5+.5*sin(131*t+sin(34*t)),3),-.47);
    });
 }
 // Shoe on damp grit as the observer takes a step back.
 Band rubber(154,83),scuff(1690,1230);
 event(13.74,.6,[&](int i,double t){
   pan(i,(.044*rubber()+.03*scuff())*(pulse(t,.139,.052)+.53*pulse(t,.25,.08)),-.26);
 });
 // Staggered membrane tension. Bands narrow and climb as the lip stretches.
 for(int k=0;k<35;k++){
    double at=randomRange(17.9,20.14),side=randomRange(-.63,.63),pitch=randomRange(118.,292.);
    Band flex(pitch,19),brittle(pitch*3.85,137),tear(2045,1041);
    event(at,.49,[&](int i,double t){
      double envelope=gate(t,.013,.093)*(.31+.69*pow(.5+.5*sin(67*t+sin(39*t+k)),3));
      pan(i,envelope*(.049*flex()+.036*brittle()+.017*tear()),side);
    });
 }
 // Platform slap and opposite wall reflections. The last cut has a 6 ms de-click ramp.
 vector<Stereo> dry=mix;
 for(int j=0;j<21;j++){
   double delay=randomRange(.036,.47),v=.116*exp(-5*delay);
   for(int i=round(delay*rate);i<(int)mix.size();i++){
     auto &a=dry[i-int(round(delay*rate))];mix[i].l+=v*a.r;mix[i].r+=v*a.l;
   }
 }
 for(int i=0;i<(int)mix.size();i++){
   double ramp=ease(0,.027,i/rate)*ease(0,.006,(mix.size()-1-i)/rate);
   double t=i/(rate*stretch);
   double pause=ease(16.31,17.07,t)*(1-ease(17.57,18.18,t));
   ramp*=1.-.929*pause;
   for(double a:{mix[i].l,mix[i].r}){
      float v=.826*ramp*tanh(2.16*a);
      fwrite(&v,4,1,stdout);
   }
 }
}
