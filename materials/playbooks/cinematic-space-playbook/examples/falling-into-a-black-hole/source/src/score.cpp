// Original score and sound design, 48 kHz. No samples. Write stereo f32le to stdout.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
namespace {
constexpr int rate=48000,N=24*rate;
constexpr double tau=6.283185307179586;
struct Stereo { double a,b;
    Stereo operator*(double g)const{return {a*g,b*g};}
    void operator+=(Stereo o){a+=o.a;b+=o.b;}
};
vector<Stereo> direct(N),sendBus(N);
uint32_t rng=145131;
double rnd(){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return (double(rng)/2147483648.)-1.;}
double sat(double x){return clamp(x,0.,1.);}
double ss(double x){x=sat(x);return x*x*(3-2*x);}
double sine(double phase){return sin(tau*phase);}
double hz(double midi){return 440.*exp2((midi-69.)/12.);}
double envelope(double t,double a,double peak,double end){return ss((t-a)/(peak-a))*ss((end-t)/(end-peak));}
Stereo pan(double x,double p){return {x*sqrt(.5-.5*p),x*sqrt(.5+.5*p)};}
void add(int i,Stereo x,double wet){direct[i]+=x;sendBus[i]+=x*wet;}
struct Low {
    double v=0;
    double step(double x,double freq){return v+=(x-v)*(1.-exp(-tau*freq/rate));}
};
// Multiple independent string desks. Each has its own slight pitch drift and vibrato.
void voices(int key,double on,double peak,double off,double gain,int harmonics,double width){
    double f=hz(key);
    for(int j=0;j<7;j++){
        double detune=1+.0057*rnd(),ph=rnd(),pm=rnd(),drift=.08+.12*(1+rnd());
        double vib=4.3+.65*rnd(),p=width*(j-3.)/3,offset=.082*rnd();
        double strength=gain*(1.+.17*rnd())/sqrt(7.);
        double init[16];for(auto& x:init)x=rnd()*.5;
        for(int i=max(0,int(on*rate));i<min(N,int(off*rate));i++){
            double t=i/double(rate);
            double e=envelope(t,on,peak+offset,off);
            double lfo=sine(t*drift+pm);
            ph+=f*detune*(1+.0016*lfo+.0019*sine(t*vib+pm)*(.64+.34*lfo))/rate;
            double b=.43+.38*e+.08*lfo,v=0,weight=1;
            for(int h=1;h<=harmonics;h++){
                v+=sine(ph*h+init[h])*(weight/h);
                weight*=b;
            }
            add(i,pan(v*e*strength*(.91+.09*lfo),p),.38);
        }
    }
}
// Struck, slightly inharmonic glass. Each mode has an independent damping time.
void glass(double on,int key,double gain,double place,double length){
    const double modes[]={1.,2.003,2.996,4.15,5.43,6.82,8.39,10.17};
    const double amp[]={.63,.35,.29,.19,.113,.079,.061,.044};
    for(int j=0;j<8;j++){
        double f=hz(key)*modes[j],phase=rnd(),p=place+.19*rnd();
        for(int i=max(0,int(on*rate));i<N;i++){
            double x=i/double(rate)-on;
            double env=ss(x/.013)*exp(-(1.+j*.39)*x/length);
            if(x>.1&&env<.00001)break;
            double y=sine(phase+f*x+.22*exp(-7*x))+.62*sine(phase+.3+f*1.0021*x);
            add(i,pan(y*amp[j]*gain*env,p),.72);
        }
    }
}
void impact(double on,double tone,double level,double decay){
    Low air,body,bass;
    double phase=0;
    for(int i=max(0,int(on*rate));i<min(N,int((on+decay*7)*rate));i++){
        double t=i/double(rate)-on,n=rnd();
        double e=ss(t/.009)*exp(-t/decay);
        phase+=tone*(1.+1.6*exp(-32*t)+.14*exp(-4*t))/rate;
        double note=tanh(1.4*sine(phase)+.37*sine(phase*2.006)+.24*sine(phase*3.011));
        double crack=air.step(n,3500.)*exp(-19*t);
        double roll=body.step(n,250.)*exp(-3*t)+bass.step(n,89.);
        double v=e*level*(.78*note+1.02*crack+5.65*roll);
        add(i,pan(v,0),.19);
    }
}
void wind(double a,double peak,double b,double gain,double bottom,double top,double panDir){
    for(int k=0;k<2;k++){
        Low lo,hi,slow;
        double phase=rnd();
        for(int i=max(0,int(a*rate));i<min(N,int(b*rate));i++){
            double t=i/double(rate),e=envelope(t,a,peak,b);
            double cutoff=bottom*pow(top/bottom,e);
            double texture=.79+.12*sine(t*1.8+phase)+.09*sine(t*.42-phase);
            double flow=lo.step(rnd(),cutoff);
            double air=flow-hi.step(flow,cutoff*.24);
            double roar=slow.step(rnd(),64.);
            double sound=(air*sqrt(4300./cutoff)*.64+roar*2.18)*e*gain*texture;
            double pos=.38*panDir*sin(2.6*(t-peak)/(b-a))+(k?-.54:.54);
            add(i,pan(sound,pos),.34);
        }
    }
}
void score(){
    // D pedal, the conjunction and the skim.
    impact(-.063,36.71,.9,1.67);
    wind(-.83,.54,3.12,.39,180,1370,-1);
    voices(38,-1.,.75,6.7,.25,12,.53); voices(45,-.4,2.64,7.1,.175,9,.68);
    voices(57,-1.3,1.86,5.92,.082,7,.76); voices(65,.16,2.98,6.4,.071,5,.9);
    voices(69,1.42,3.2,6.5,.08,4,.78);voices(76,1.,2.82,4.82,.034,3,.93);
    glass(2.75,81,.135,.18,1.25);
    glass(2.93,88,.053,-.52,1.8);
    wind(1.66,2.82,3.71,.26,350,4230,.95);
    wind(2.42,5.8,7.3,.58,130,1950,-1);
    impact(5.82,29.14,1.05,1.45);
    voices(34,4.02,6.19,10.7,.31,15,.46);
    voices(41,4.81,6.76,11.9,.21,12,.78);
    voices(50,3.47,6.12,11.4,.157,8,.95);
    voices(62,5.18,8.63,12.4,.135,8,.63);
    voices(69,5.25,6.53,10.68,.068,7,.89);
    glass(5.88,69,.118,-.34,1.44);
    // Accelerating pressure pulses as the camera banks around the high side.
    double beats[]={7.27,8.51,9.57,10.45,11.16,11.73};
    for(int k=0;k<6;k++){
        impact(beats[k],k<2?43.65:36.71,.34+.036*k,.31);
        wind(beats[k]-.42,beats[k],beats[k]+.46,.11+.02*k,113,810,k%2?-1.:1.);
    }
    voices(36,7.13,10.3,12.58,.23,12,.76);
    voices(48,8.16,11.22,12.47,.18,11,.82);
    voices(55,8.2,10.66,12.24,.12,9,.86);
    voices(64,8.7,11.61,12.91,.094,7,.77);
    voices(70,9.22,11.53,12.75,.072,6,.92);
    wind(7.42,11.62,13.62,.73,139,2650,1);
    impact(11.91,36.71,1.18,1.71);
    voices(38,11.,12.68,17.5,.33,14,.61);
    voices(45,10.8,13.36,17.23,.25,10,.75);
    voices(57,11.1,12.53,15.95,.142,7,.87);
    voices(65,11.32,12.79,15.45,.084,7,.98);
    wind(11.51,13.46,15.98,.33,520,3260,-1);
    // Horizon. Let the low end recede and expose the suspended chord.
    glass(14.43,76,.077,-.3,2.18);
    voices(62,13.63,16.87,21.55,.142,5,.81);
    voices(69,14.17,17.3,21.25,.121,4,.97);
    voices(76,15.49,18.98,22.72,.087,4,.83);
    voices(81,16.27,19.48,22.61,.044,4,.8);
    voices(86,17.38,20.95,22.74,.045,3,.98);
    wind(13.72,16.83,19.02,.38,64,1070,1);
    impact(16.89,32.70,.82,1.8);
    voices(36,15.5,17.94,20.39,.249,8,.53);
    voices(43,15.58,18.07,20.49,.173,8,.69);
    glass(18.86,86,.098,.52,1.23);
    glass(19.71,81,.068,-.42,1.4);
    glass(20.68,88,.046,.22,1.2);
    voices(38,18.39,21.68,22.92,.35,12,.52);
    voices(45,18.9,21.73,22.78,.201,11,.88);
    voices(54,18.52,21.81,22.71,.135,7,.77);
    voices(62,19.36,22.26,22.78,.162,7,.86);
    voices(69,19.45,22.37,22.77,.132,6,.91);
    wind(18.74,22.59,22.83,.83,122,3700,-1);
    // A continuous descending subharmonic, with a counter-moving cluster of overtones.
    double phase=0,up[6]={};
    for(int i=0;i<N;i++){
        double t=i/double(rate);
        double slide=ss((t-5.)/17.57);
        phase+=hz(29-8*slide)/rate;
        double deep=.18+.15*envelope(t,4,11.7,15.3)+.22*envelope(t,15.,21.94,22.78);
        add(i,pan((sine(phase)+.38*sine(2*phase+.01)+.18*sine(phase*3.002))*deep,0),.07);
        double rise=envelope(t,14.3,22.49,22.84);
        for(int j=0;j<6;j++){
            double f=55*exp2(j+.035*rnd()*.006+1.48*pow(sat((t-15.)/7.73),2.8));
            up[j]+=f/rate;
            add(i,pan(sine(up[j])*rise*.043/sqrt(j+1.),sine(.086*t+.143*j)*.84),.61);
        }
    }
}
// Eight-line orthogonal feedback network with damped, decorrelated returns.
void room(){
    const int l[8]={2363,2549,2791,3187,3529,3907,4283,4931};
    vector<double> d[8];Low filter[8];double a[8]={};Low lowA,lowB;
    for(int j=0;j<8;j++)d[j].resize(l[j]);
    for(int i=0;i<N;i++){
        double mean=0;
        for(int j=0;j<8;j++){
            a[j]=filter[j].step(d[j][i%l[j]],4170.);
            mean+=.25*a[j];
        }
        Stereo s=sendBus[i];
        s.a-=lowA.step(s.a,113.);s.b-=lowB.step(s.b,113.);
        for(int j=0;j<8;j++){
            double in=(j&1?s.a:s.b)*(j&2?-.5:.5);
            d[j][i%l[j]]=in+.875*(mean-a[j]);
        }
        direct[i]+=Stereo{a[0]-a[1]+a[2]+a[3],a[4]-a[5]-a[6]+a[7]}*.60;
    }
}
}
int main(){
    score();room();
    for(int i=0;i<N;i++){
        double t=i/double(rate);
        direct[i]=direct[i]*(ss(t/.024)*(1.-ss((t-22.48)/.205)));
    }
    impact(22.758,42.,.47,.31);glass(22.757,86,.168,-.18,.63);
    glass(22.79,93,.084,.54,.56);
    glass(22.913,81,.053,-.53,.57);
    wind(22.754,22.817,23.74,.32,710,4870,.65);
    Low dc[2],power;
    for(int i=0;i<N;i++){
        double a=direct[i].a,b=direct[i].b;
        a-=dc[0].step(a,21.);b-=dc[1].step(b,21.);
        double level=sqrt(power.step((a*a+b*b)*.5,11.));
        double k=1.08/sqrt(1.+1.55*level);
        double out=.885*ss((24.-i/double(rate))/.23);
        float x[2]={float(out*tanh(k*a)),float(out*tanh(k*b))};
        fwrite(x,sizeof(float),2,stdout);
    }
}
