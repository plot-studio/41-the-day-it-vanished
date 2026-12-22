#pragma once
#include "organism.hpp"
// Seconds, pan right, pitch up, wrist roll, vertical field of view, exposure.
struct Cue{float t,pan,tilt,roll,fov,ev;};
const Cue cues[]={
 {0,5.5,-.6,-1.8,79,1.04},{1.23,5.92,-.44,-.81,79,1.04},
 {2.43,9.48,1.84,.2,79,1.04},{3.8,15.8,5.3,-1.22,77,1},
 {5.5,21.5,9.4,-.32,73,1},{6.6,27.6,10.8,.77,73,.98},
 {8.22,38,9.4,-.41,75,1},{8.84,39,7.4,-1.77,76,1.02},
 {10.6,36,19,-.5,77,.98},{11.71,35,25,.72,78,.96},
 {13.15,41,31,2,79,.97},{14.31,40.1,32.6,1.6,79,1},
 {15.31,30,42,-1.8,79,1.01},{16.23,13,50,-4.3,79,1.045},
 {17.02,9,55,-2.1,79,1.09},{17.74,13,56.6,-1.65,79,1.09},
 {18.43,24,65.9,1.73,79,1.145},
 {19.14,24.8,68.9,3.46,79,1.19},{20,31,70.7,.6,79,1.25}};
float wiggle(float x){
 return sinf(x)*.61f+sinf(x*2.32f+1.4f)*.31f+sinf(x*4.71f+.34f)*.12f+sinf(x*9.67f+2)*.058f+sinf(x*14.21f)*.03f;
}
float volts(float t){
 float d=1;
 // The lamps on the near platform are on a separate circuit.
 for(float a:{16.16f,16.34f})d*=1-.91*gauss((t-a)/.056f);
 return d;
}
Frame camera(float t,int w,int height,float dx,float dy){
 int last=size(cues)-1,i=0;while(i+1<last&&cues[i+1].t<t)i++;
 auto track=[&](float Cue::* key){
   auto at=[&](int n){return cues[clamp(n,0,last)].*key;};
   float r=(t-cues[i].t)/(cues[i+1].t-cues[i].t);
   return cubic(X*at(i-1),X*at(i),X*at(i+1),X*at(i+2),r).x;
 };
 float shock=0;
 for(float a:{8.31f,13.1f,18.88f}){float e=max(0.f,t-a);shock+=sinf(44*e)*expf(-6*e)*(a>18?1.84f:1.08f);}
 float step=sm(13.32,14.14,t);
 float retreat=.23*sm(12.9,13.49,t)+.63*step+.14*sm(14.16,15.7,t);
 float dip=gauss((t-13.86)/.153)-.37*gauss((t-14.09)/.125);
 float brace=sm(16.85,17.29,t)*(1-sm(17.72,18.14,t));
 float tension=(.32+.68*sm(5,14,t)+.4*gauss((t-13.9)/.45))*(1-.74*brace);
 float drag=.67*gauss((t-1.77)/.21)-.47*gauss((t-2.12)/.26);
 float twitch=.13*wiggle(16.11*t+9)*tension;

 float pan=deg*(track(&Cue::pan)+tension*wiggle(3.9*t)+shock*.38-drag-.57*dip+twitch);
 float tilt=deg*(track(&Cue::tilt)+tension*wiggle(4.83*t+152)-1.32*dip-shock-.41*drag-twitch*.61);
 float roll=deg*(track(&Cue::roll)+tension*.93*wiggle(2.8*t+8)+shock*.64+dip*.81);
 Frame f={};
 f.eye=P(-1.27+.076*wiggle(1.87*t)-.47*retreat,1.568+.03*wiggle(1.5*t)-.079*retreat-shock*.021-.064*dip,.31*sm(1,6,t)+.038*wiggle(t*2.43)-1.18*retreat);
 f.forward=P(sinf(pan)*cosf(tilt),sinf(tilt),cosf(pan)*cosf(tilt));
 V right=unit(cross3(Y,f.forward)),up=cross3(f.forward,right);
 f.right=right*cosf(roll)+up*sinf(roll);f.up=cross3(f.forward,f.right);
 f.film={tanf(deg*track(&Cue::fov)*.5f),t,track(&Cue::ev),volts(t)};
 f.jitter={2*dx/w,2*dy/height,float(w),float(height)};
 for(int k=0;k<9;k++){V p=lampSites[k];f.lamps[k]={p.x,p.y,p.z,k<4?volts(t-.025*k):1.f-.87f*gauss((t-8.36-.022*(k-5))/.052)-.35f*gauss((t-8.54)/.048)-.44f*gauss((t-13.23)/.061)};}
 f.lamps[9]={.62f,3.04f,27.6f,-1};
 f.body=centre(t);f.foot=stepPoint(gait[0],t);
 return f;
}
// Short-lived specks kicked off the ballast, most visible in a lamp's beam.
void debris(Mesh&m,float t,const Frame& f){
 for(int hit=0;hit<3;hit++){
    float time=t-(hit==0?8.41f:hit==1?13.31f:15.42f);
    if(time<0||time>2.4)continue;
    rng.seed(347+hit);
    for(int j=0;j<163;j++){
       float u=(time-rnd(0,.56))/rnd(.55,1.72);
       V a=hit==0?P(rnd(4,10),-.4,rnd(5,15)):P(rnd(-1,5),rnd(.2,5.6),rnd(2.1,9));
       V vel=P(rnd(-3,-.33),rnd(.54,2.46),rnd(-1,.3));
       float w=rnd(.002,.019);
       if(u<=0||u>=1)continue;
       V q=a+vel*u-Y*(u*u*1.5f);
       w*=sinf(kPi*u);
       m.quad(q,f.right*w,f.up*(1.6f*w),rgb(0xc8b898),MOTE);
    }
 }
}
