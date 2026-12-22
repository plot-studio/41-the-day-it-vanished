#pragma once
#include "mesh.hpp"
// The mantle's local axis points up and away from the observer.
// The body arrests while the loose tissue carries on, then recovers the lost travel.
float attention(float t){
 return t-.49f*sm(16.83,17.60,t)+.49f*sm(17.63,19.98,t);
}
V centre(float time){
 float t=attention(time);
 float s=sm(.7,26,t);
 return P(24.4-25*s+.63*sin(.64*t),30.4-11.6*s-2.15*sm(18.5,20.4,t)+.65*cos(1.42*t)-.86*gauss((t-8.53)/.61)-1.37*gauss((t-19.23)/.55),44-46*s);
}
V cubic(V a,V b,V c,V d,float t){return b+.5f*t*((c-a)+t*((2.f*a-5.f*b+4.f*c-d)+t*(3.f*(b-c)+d-a)));}
struct Node{V p;float r;};
Node along(const vector<Node>& pts,float f){
 float a=sat(f)*(pts.size()-1);int i=min(int(pts.size())-2,int(a));
 Node A=pts[max(i-1,0)],B=pts[i],C=pts[i+1],D=pts[min((int)pts.size()-1,i+2)];
 return {cubic(A.p,B.p,C.p,D.p,a-i),cubic(X*A.r,X*B.r,X*C.r,X*D.r,a-i).x};
}
// Parallel-transported cross sections prevent twisting at a folded joint.
void cord(Mesh&m,const vector<Node>& path,float t,int count,int sides,V color,float aspect,float phase,bool muscle=false){
 V a=unit(P(.2,.14,1)),b=O; Node pt;
 m.surface(count,sides,[&](float f,float ang){
   if(ang==0){
     pt=along(path,f);
     V d=unit(along(path,f+.001).p-along(path,f-.001).p);
     b=unit(cross3(d,a));a=cross3(b,d);
   }
   float theta=ang+phase+.37*sin(7*f+phase+.21*t);
   float tendon=powf(.5+.5*cosf(7*theta+2*sinf(3*theta)),5);
   float folds=sinf(215*f+3*sinf(3*ang+14*f)+phase+.45*t);
   float pulse=.5+.5*sinf(32*f+phase-2.4*t+1.72*cos(3*ang+phase));
   float r=(1+.019f*pulse+.022f*folds*pulse)*max(.002f,pt.r)*(1+.078f*sin(3*theta+12*f)+.053f*cos(5*ang-21*f)+.043f*cos(2*ang+5*f)+.13f*tendon+(muscle?.024f*folds:0));
   V p=pt.p+(cosf(ang)*a*aspect+sinf(ang)*b)*r;
   return Vertex{p,O,color*(.95f+.14f*tendon),{ang*1.9f,f*31},float(muscle?SKIN:THREAD),.83f+.14f*tendon+.06f*folds};
 });
}
const V hideC=rgb(0x51443e);
struct Gait{V rest,land,hip;float start,end,lift,bend,girth;};
const Gait gait[]={
 {{16.2,-1,42},{16.6,-1,12.1},{-7.1,1,3},0.09,8.26,7.45,-1,1.28},
 {{28,-1,43},{17,-1,-3},{7.1,1,2},6.65,13.04,9.25,1,1.17},
 {{19.65,-1,26},{-11,-1,5.4},{-7.3,1,-2.8},11.6,18.85,15.3,-1,1.53},
 {{43,-1,52},{25,-1,25},{6,1,5.5},3.9,11.68,6.3,1,1.48},
 {{-10,-1,64},{-9,-1,26},{-3.5,1,6.2},6.6,14.7,10,-1,1.07},
 {{37,-1,26},{14,-1,-18},{6.5,1,-4.1},13.3,20.8,12,1,.93}};
V stepPoint(Gait g,float t){
 float u=sat((t-g.start)/(g.end-g.start));
 if(g.start<.2f)u+=.077f*sm(.12,1.53,t)*(1-sm(1.68,5.26,t));
 return lerp1(g.rest,g.land,sm(.04,.975,u))+Y*(g.lift*powf(max(0.f,sinf(kPi*u)),1.32f));
}
void walker(Mesh&m,float t,int j){
 Gait g=gait[j];float s=g.bend,w=g.girth,phase=1.73*j;
 V hip=centre(t)+g.hip, heel=stepPoint(g,t);
 float u=sat((t-g.start)/(g.end-g.start)),fold=powf(max(0.f,sinf(kPi*u)),1.5f);
 if(j==2) heel-=Z*(9.7f*fold);
 if(j==0)heel.x-=2.25f*sm(.18,1.92,t)*(1-sm(2.1,5.7,t));
 V line=hip-heel,dir=unit(line);
 V pole=P(s,.07,j==2?-.54:-.36);
 V side=unit(pole-dir*simd_dot(dir,pole));
 // Two equal bones. The soft cap lets the long upper tendon stretch at full reach.
 float k=sqrtf(max(0.f,17.9f*17.9f-simd_length_squared(line)*.25f));
 k=10*tanhf(k*.093f);
 V joint=heel+line*.54f+side*(k*(.44f+.56f*fold)+.67f*sin(phase+.87*t));
 if(j==0)joint.x-=3.46f*sm(.06,1.73,t)*(1-sm(2.,5.3,t));
 if(j==0||j==2){
   float planted=j==0?sm(6,12,t):1-sm(11.2,13.6,t);
   joint.x=lerp1(joint.x,max(joint.x,14.2f),planted);
 }
 V a=joint-heel,b=hip-joint;
 V pull=P(.72,-.02,1)*fold;
 float squash=gauss((t-g.end-.15)/.35);
 vector<Node> path={{heel-Y*.32f,.29f*w},{heel+Y*.39f+pull*.62f,(1.17f+.27f*squash)*w},
 {heel+a*.143f+pull*1.28f,.94f*w},{heel+a*.32f+pull*.66f,.61f*w},{heel+a*.68f-side*.43f,.82f*w},
 {heel+a*.9f,1.05f*w},{joint,1.27f*w},{joint+b*.145f,.93f*w},
 {joint+b*.34f-side*.85f,.8f*w},{joint+b*.71f-side*.6f,1.43f*w},{hip,1.87f*w},{lerp1(hip,centre(t),.27),.24f*w}};
 cord(m,path,t,172,52,hideC,.81,phase,true);
 // Outer sheath pulls clear of the shank, leaving negative space under tension.
 for(int i=0;i<3;i++){
    V out=side*(i?-.95f:1.18f)+Z*((i-1)*.63f);
    vector<Node> h;
    for(int l=0;l<=8;l++){
      float f=l/8.f;Node p=along(path,.18f+.68f*f);
      h.push_back({p.p+out*(p.r*.68f+(.24f+.55f*fold)*sinf(kPi*f)),w*(.024f+.165f*abs(2*f-1)+.077f*(i==0))});
    }
    cord(m,h,t,39,9,hideC*1.15f,.84,phase);
 }
 // Three flexible load pads. Rest positions are independent of the moving hip.
 for(int i=-1;i<=1;i++){
    V v=P(i*.84,.0,-1+.4*i*i)*w;
    V toe=heel+v*(1.46f+fold*.04f)+Y*(.12f-fold*(2.75f-.93f*i))+pull*.61f;
    cord(m,{{heel+a*.245f+pull,.32f*w},{heel+Y*1.1f+v*.61f+pull,.51f*w},{lerp1(heel,toe,.74)+Y*.53f,.455f*w},{toe,.232f*w},{toe+v*.64f+Y*(fold*.32f),.009f}},t,39,18,hideC,.76,phase,true);
 }
 if(j==2){
   for(int i=0;i<23;i++){
      float f=.128+.36*i/23,theta=2.39*i;
      Node root=along(path,f);
      V direction=unit(P(cosf(theta),0,sinf(theta)));
      V q=root.p+direction*root.r*.87f;
      float length=fold*(.47+2.16*powf(abs(sinf(42.7*i)),5));
      V trail=P(.7,-.79,.31)*length;
      cord(m,{{root.p,.108f},{q,.094f},{q+trail*.38f+direction*.32f,.045f},{q+trail+X*(.12f*sinf(2*t+i)),.003f}},t,16,7,hideC,.72,i);
   }
 }
 for(int i=0;i<12;i++){
   float f=.41f+i*.015f;Node p=along(path,f);float l=(.65+2.4*abs(sin(i*15.32)))*(i%3?.58:1.47);
   V base=p.p+side*(p.r*.79f)+Z*(sinf(i*4.1)*p.r*.56f);
   V end=base+P(.29*sin(2*t+phase+i),-1,.27*fold+.06*cos(t+i))*l;
   cord(m,{{p.p,.18},{base,.134f},{lerp1(base,end,.43)+side*.26f,.055f},{end,.004f}},t,16,6,hideC,.69,i);
 }
}
void creature(Mesh&m,float t){
 for(int i=0;i<6;i++)walker(m,t,i);
 V h=centre(t);
 float freeze=attention(t);
 float notice=sm(17.40,18.78,t);
 V axis=unit(lerp1(P(.24+.12*sin(freeze*.5),1,.51+.23*cos(freeze*.47)),
                   unit(h-P(-1.74,1.51,-.86))*1.13f,notice));
 float twist=.162*sm(17.59,19.92,t);

 V u=unit(cross3(axis,Z)),v=cross3(u,axis);
 V e=u;u=u*cosf(twist)+v*sinf(twist);v=v*cosf(twist)-e*sinf(twist);
 float breath=.5+.5*sin(1.68*freeze+.7);
 // Hollow mantle, from blind throat to rolled lip, then back over the carapace.
 auto shell=[&](float f,float a){
    float delay=.19f*sin(3*a+.5)+.08f*cos(7*a)-.12f*sin(a);
    float open=sm(17.95,20.07,t+delay);
    float q=sinf(3*a+f*4+.33*sin(.7*t)),b=cosf(5*a-2*f+.27*sin(.83*t));
    float flute=powf(.5f+.5f*cosf(37*a+f*9+1.38f*q+.89f*b+.47f*sin(11*a+5*f)),2);
    float rib=powf(.5f+.5f*cosf(103*f+2.6*q+3*b+2*t),2);
    float lip=.5+.5*sinf(a*13+2*q-.38*t);
    float aperture=1.32+.39*breath+1.68*open-.31*gauss((t-17.68+delay)/.4);
    float rad=(f<.27?(.015+aperture*sm(0,.24,f)):aperture+(8.94-aperture)*sm(.27,.68,f))*(1-sm(.7,1,f));
    rad*=1+.102*q+.043*b+.073*sin(a+.31*t)+.052*flute;
    rad*=1.-.16f*gauss((f-.21)/.072)*sinf(62*f+.32*q+2*t);
    float y=4.1-10.53*sm(.06,.29,f)+4.56*sm(.32,.66,f)+6.9*sm(.59,.935,f);
    y+=(.56*q+.32*b-.54*flute-.31*rib)*sm(0,.2,f)*(1-sm(.87,1,f));
    y-=lip*gauss((f-.32)/.075)*.59+1.04*open*gauss((f-.33)/.125);
    float inner=gauss((f-.301)/.075);
    float flex=sin(119*f-8*open+4*b+1.7*sin(19*a));
    rad+=.14f*inner*flex;
    y+=inner*(.16f*flex-.38f*open*sin(5*a+1.8*open))+.053f*sin(18*a-72*f+2*q+freeze);
    V p=h+axis*y+u*(rad*cosf(a)*1.23f)+v*(rad*sinf(a)*.91f);
    V col=lerp1(rgb(0x241714),rgb(0x685448),sm(.21,.35,f))*(.71f+.31f*flute+.17f*rib);
    return Vertex{p,O,col,{a*4,f*39},MANTLE,.02f+(.69f+.15f*flute+.12f*rib)*sm(.19,.33,f)};
 };
 m.surface(156,416,shell);
 // Longitudinal vanes overlap like the plates under a shell.
 for(int j=0;j<43;j++){
    float a=j*tau/43;vector<Node> r;
    for(int i=0;i<=12;i++){
      float k=i/12.f;
      V p=shell(.247+.421*k,a-.29*k+.042*sin(9*k+t+j)).p;
      r.push_back({p-axis*(.21f*sinf(kPi*k)),.045f+.257f*sinf(kPi*k)*(.7f+.25f*sinf(j*35))});
    }
    cord(m,r,t,48,11,hideC*(1.07f+.33f*sinf(j*1.17)),.73,a,true);
 }
 // Thin curled combs open in a travelling wave just inside the rim.
 for(int j=0;j<103;j++){
    float a=tau*j/103+.015*sinf(1.25*j), s=.5+.5*sinf(97.8*j);
    float pull=sm(17.94,20.13,t+.29*sinf(a*3+.5)+.11*cosf(a*7));
    V radial=u*cosf(a)+v*sinf(a), tangent=-u*sinf(a)+v*cosf(a);
    V base=shell(.296f,a).p;
    V r=radial*(.43f+.49f*s)*(.92f+.73f*pull);
    V slip=tangent*(.28f+.31f*sinf(a*5+t));
    V tip=base-r+slip-axis*(.18f+pull*(.35f+1.36f*s*s));
    cord(m,{{shell(.358,a).p,.089f},{base,.107f},{base-r*.31f+slip*.74f-axis*.35f,.092f},{lerp1(base,tip,.69f)-axis*.27f,.045f},{tip,.004f}},t,22,8,rgb(0x957d62)*(.59f+.57f*s),.48,a);
 }
 // Frayed filter threads lag the mantle. Leave one side of the throat bare.
 for(int i=0;i<151;i++){
   float a=i*2.39996;float seed=abs(sinf(i*123.16));
   if(sin(a)<-.53&&i%5)continue;
   float f=.31+.218*seed;
   V q=shell(f,a).p;
   float len=(.42+powf(seed,7)*6.85)*(1+.42*cos(a));
   float lag=.24f*sin(1.48*t+a+seed)-.37f*gauss((t-17.46)/.58)+.22f*gauss((t-18.21)/.34);
   V drop=P(.096*sin(t*.9+a)+.17+lag,-1,.22+.136*cos(t*.75+a)+.49*lag)*len;
   V curl=P(sinf(t*2.26+a),.25*cosf(2*t+a),cosf(t*1.76+a))*(.094f*len);
   float w=.051+.077*(1-seed)+.072*(i%8==0);
   cord(m,{{q+axis*.5f,w*2},{q,w*1.5f},{q+drop*.27f,w*.77f},{q+drop*.66f+curl*.51f+u*(.24f*sinf(a+t)),w*.34f},{q+drop+curl,.004f}},t,22,6,hideC,.65,a);
 }
}
