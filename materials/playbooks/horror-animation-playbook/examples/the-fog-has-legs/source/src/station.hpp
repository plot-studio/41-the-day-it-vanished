#pragma once
#include "mesh.hpp"
const V steel=rgb(0x586062),ink=rgb(0x222d30),silver=rgb(0xb1b7b4),oxide=rgb(0x784931);
const V bulb=P(2.14,1.49,.81);
const V lampSites[]={{-2.32,4.38,5.7},{-2.32,4.38,20.7},{-2.32,4.38,35.7},{-2.32,4.38,50.7},
 {9.85,4.38,-6},{9.85,4.38,8.7},{9.85,4.38,23.4},{9.85,4.38,38.1},{9.85,4.38,52.8}};
void lamp(Mesh& m,V p){
 int dir=p.x>0?-1:1;
 V b=p-Y*p.y-X*(dir*.67f),t=b+Y*4.53f;
 m.rod(b,t,.085,steel,16,.05);
 m.rod(b,b+Y*.67f,.116,ink,16);
 for(float h:{.09f,.66f,1.22f,3.9f,4.41f})m.rod(b+Y*h,b+Y*(h+.045f),h<1?.125:.088,ink,12);
 m.rod(t-Y*.16f,t+X*(dir*.19f),.044,steel);
 m.rod(t,t+X*(dir*.82f),.044,steel);
 m.box(p+Y*.097f,P(1.08,.112,.319),ink,METAL);
 m.box(p+Y*.16f,P(.96,.04,.252),steel,METAL);
 m.box(p+Y*.008f,P(.973,.082,.26),bulb,LIGHT);
 for(float k:{-.392f,.39f})m.box(p+X*k,P(.017,.09,.268),steel,METAL);
 m.box(b+Y*1.49f,P(.17,.38,.16),steel,METAL);
 m.box(b+P(0,1.54,-.083),P(.084,.102,.01),rgb(0xe4b547));
 if(p.z<11||p.z>28){
    V s=b+Y*2.94f+X*(dir*.27f);
    m.box(s,P(.74,.82,.13),silver,METAL);
    m.quad(s-Z*.067f,X*.718f,-Y*.798f,white,SIGN,p.x<0?0:1);
    m.box(s-Y*.425f,P(.748,.025,.138),ink);
 }
}
void bench(Mesh&m,float x,float z,int d){
 V p=P(x,.04,z),c=rgb(0x854f31);
 for(int i=0;i<6;i++)m.box(p+P(d*(i*.085-.21),.415,0),P(.077,.04,2.14),c*rnd(.8,1.1),TIMBER);
 for(int i=0;i<4;i++)m.block(p+P(-d*(.27+i*.013),.56+i*.1,0),X*.052f,P(-.012*d,.09,0),Z*2.14f,c*rnd(.8,1.15),TIMBER);
 for(float u:{-.84f,.84f}){
   V q=p+Z*u;
   m.box(q-Y*.02f,P(.44,.054,.152),ink,METAL);
   m.box(q+Y*.17f,P(.12,.38,.082),ink,METAL);
   m.box(q+Y*.356f,P(.592,.082,.064),ink,METAL);
   m.beam(q+P(-d*.27,.35,0),q+P(-d*.36,.92,0),.053,ink);
   m.rod(q+P(d*.214,.4,0),q+P(d*.214,.655,0),.021,ink);
   m.rod(q+P(d*.214,.655,0),q+P(-d*.31,.655,0),.023,ink);
 }
}
void shelter(Mesh&m,float x,float z,int d){
 V p=P(x,0,z);
 for(int j=-3;j<=3;j++){
  V q=p+Z*(j*1.36f);
  m.box(q+Y*1.34f,P(.1,2.68,.084),ink,METAL);
  if(j<3){
    m.box(q+P(0,1.36,.68),P(.02,2.38,1.31),rgb(0x536366),GLASS);
    for(float y:{.39f,1.71f,2.43f})m.box(q+P(0,y,.68),P(.058,.048,1.35),ink,METAL);
  }
  if(j%2){
    m.beam(q+Y*2.6f,q+P(d*2.5,2.85,0),.091,steel);
    m.beam(q+Y*1.97f,q+P(d*.91,2.67,0),.088,steel);
  }
 }
 m.block(p+P(d*1.11,2.794,0),P(2.84,d*.28,0),Y*.12f,Z*8.6f,steel,METAL);
 m.box(p+P(d*2.54,2.89,0),P(.084,.235,8.62),ink,METAL);
 m.box(p+P(d*2.583,2.925,0),P(.004,.045,8.62),rgb(0xcb8246));
 for(float f:{-2.f,2.f}){
   m.box(p+P(d*1.2,2.7,f),P(.13,.05,1.65),bulb*.84f,LIGHT);
   bench(m,x+d*.52,z+f,d);
 }
 V q=p+P(.09*d,1.77,0);
 m.box(q,P(.082,.55,2.66),silver,METAL);
 m.quad(q+X*(.043f*d),Z*(d*2.64f),-Y*.52f,white,SIGN,2);
}
void tree(Mesh&m,V p,V dir,float rad,int depth){
 V end=p+dir;
 m.rod(p,end,rad,rgb(0x352f29)*rnd(.65,1.45),depth>3?7:3,rad*.66,BASE);
 if(depth==0){
   // Remnant clusters on the far trees.
   for(int j=0;j<4;j++){
     float a=(end.z*29+end.y*42+j)*4.17f;
     V offset=P(cosf(a),-.7,sinf(a))*(.13f+.08f*sinf(a));
     V tint=rgb(0x433e28)*(.72f+.5f*cosf(a));
     m.quad(end+offset*.4f,offset*.75f,P(.054,.055,.06),tint);
   }
   return;
 }
 int n=depth<3?2:3;
 for(int i=0;i<n;i++){
   float a=rnd(0,tau);V q=P(cosf(a),rnd(-.24,.75),sinf(a));
   V v=unit(unit(dir)+q*rnd(.51,1.4))*simd_length(dir)*rnd(.51,.87);
   tree(m,lerp1(p,end,i?rnd(.52,1):1),v,rad*(i?.48f:.7f),depth-1);
 }
}
void station(Mesh&m){
 rng.seed(211);
 for(int i=0;i<2;i++){
   float x=i?8:0,d=i?1:-1;
   m.box(P(x+3*d,-.635,28),P(5.82,1,78),rgb(0x57544b),CONCRETE);
   m.box(P(x+3.39*d,-.09,28),P(5.26,.178,78),rgb(0x777976),CONCRETE);
   for(int j=-9;j<68;j++){
     m.box(P(x+d*.38,-.085,j),P(.759,.17,.995),rgb(0xa8a59a)*rnd(.88,1.05),CONCRETE);
     m.box(P(x+d*.56,-.012,j),P(.39,.036,.989),rgb(0xb4a48a),CONCRETE);
   }
   for(int j=-2;j<69;j+=2){
    V b=P(x+d*4.47,0,j);
    m.box(b+Y*.59f,P(.064,1.18,.064),ink,METAL);
    for(float h:{.1f,.98f,1.17f})m.rod(b+Y*h,b+Y*h+Z*2,.024,steel);
    for(int k=0;k<16;k++)m.rod(b+Z*(k*.125f)+Y*.09f,b+Z*(k*.125f)+Y*1.14f,.009,ink,4);
   }
 }
 for(V p:lampSites)lamp(m,p);
 bench(m,-3.48,9.6,1);bench(m,11.44,4,-1);bench(m,11.44,32,-1);
 shelter(m,11.89,16,-1);shelter(m,-4.25,28,1);
 // Drain covers, gum, windblown leaves and scraps.
 for(int j=0;j<11;j++){
    V p=P(-1.42,.002,2+j*4.6);
    m.box(p,P(.23,.012,.34),ink,METAL);
    for(int k=-4;k<=4;k++)m.box(p+Z*(k*.034f)+Y*.007f,P(.206,.008,.015),steel,METAL);
 }
 for(int j=0;j<580;j++){
    size_t first=m.v.size();
    float a=rnd(0,tau),l=rnd(.025,.133);V p=P(rnd(-4,-.08),.009,rnd(.3,23));
    V h=P(sinf(a),0,cosf(a))*l,w=cross3(h,Y)*rnd(.14,.33);
    V c=(j%3==0?rgb(0xbf7733):rgb(0x64513a))*rnd(.33,1.2);
    if(j%7==0)p.x=rnd(-1.08,-.96);
    for(int side:{-1,1}){
     for(int k=0;k<4;k++){
       auto leaf=[&](float u){return p+h*(u-.5f)+w*(side*sinf(kPi*u)*(.84f+.15f*cosf(16*u)))+Y*(.008f*sinf(5*u)+.004f);};
       float u=k*.25f;
       V r=p+h*(u-.5f);
       unsigned start=m.v.size();
       for(V a:{r,r+h*.25f,leaf(u),leaf(u+.25f)})m.v.push_back({a,Y,c*(side<0?.69f:1.f),{0,0},BASE,1});
       m.connect(start,2);
     }
    }
    m.quad(p+h*.56f,h*.22f,w*.082f,c*.6f);
    if(j%4==0||j%11==0)for(size_t id=first;id<m.v.size();id++){
       m.v[id].mat=LEAF;m.v[id].uv={p.x,p.z};
    }
 }
 // Rail chairs, paired fasteners, sleepers, web, foot and running surface.
 m.box(P(4,-1.3,26),P(190,.46,140),rgb(0x494443),EARTH);
 for(float x:{2.19f,5.81f}){
   for(int j=-15;j<108;j++){
      V p=P(x,-1.025,j*.618);
      m.box(p,P(2.62,.17,.255),rgb(0x625c51)*rnd(.74,1.15),CONCRETE);
      for(float u:{-.754f,.754f}){
       m.box(p+P(u,.103,0),P(.335,.044,.192),rgb(0x2d2821),METAL);
       for(float o:{-.124f,.124f})m.box(p+P(u+o,.15,0),P(.053,.059,.091),oxide*rnd(.56,1),METAL);
      }
   }
   for(float u:{-.754f,.754f}){
    V p=P(x+u,-.891,28);
    m.box(p,P(.145,.028,82),oxide,METAL);
    m.box(p+Y*.068f,P(.029,.126,82),oxide*.83f,METAL);
    m.box(p+Y*.135f,P(.073,.045,82),steel,RAIL);
   }
 }
 // Individual faceted ballast stones.
 for(int i=0;i<48000;i++){
   float x=rnd(.01,7.99),z=rnd(-1,16); V p=P(x,rnd(-1.055,-1.003),z);
   float l=rnd(.024,.081);V c=rgb(0x676461)*rnd(.38,1.27);
   V apex=p+P(rnd(-.4,.4),rnd(.43,1.02),rnd(-.4,.4))*l;
   float rot=rnd(0,tau);
   V last=O;
   for(int j=0;j<5;j++){
     V b=p+P(cosf(rot+j*kPi/2),-.33,sinf(rot+j*kPi/2))*l;
     if(j){V n=unit(cross3(b-apex,last-apex));unsigned k=m.v.size();
       for(V v:{last,b,apex})m.v.push_back({v,n,c,{0,0},STONE,v.y==apex.y?1.f:.57f});m.tri(k,k+1,k+2);}
     last=b;
   }
 }
 // Overhead line equipment. Keep the open sky over the near platform.
 for(int i=0;i<4;i++){
   float z=12.9+i*23;
   V b=P(8.84,0,z);
   for(float u:{-.147f,.147f})m.box(b+P(u,3.74,0),P(.044,7.48,.287),steel,METAL);
   m.box(b+Y*3.74f,P(.27,7.48,.035),steel,METAL);
   m.box(b+Y*.14f,P(.55,.28,.54),rgb(0x88837a),CONCRETE);
   for(int h=0;h<15;h++)m.box(b+Y*(h*.46f+.58f),P(.39,.034,.315),ink,METAL);
   for(float y:{6.14f,6.47f})m.beam(b+Y*y,P(1.02,y,z),.075,steel);
   for(int j=0;j<18;j++)m.beam(P(1.05+.42*j,6.14+.33*(j%2),z),P(1.47+.42*j,6.47-.33*(j%2),z),.039,steel);
   m.rod(b+Y*7.42f,P(2.07,6.46,z),.023,ink);
   for(float x:{2.19f,5.81f}){
    m.rod(P(x,6.19,z),P(x,4.89,z),.026,ink);
    for(int h=0;h<7;h++)m.rod(P(x,5.77+.059*h,z),P(x,5.81+.059*h,z),.105,rgb(0x43372e));
    m.rod(P(x-.77,5.53,z),P(x,4.88,z),.031,steel);
    m.rod(P(x-.77,5.53,z),P(x,5.53,z),.027,ink);
   }
 }
 for(float x:{2.19f,5.81f,8.72f}){
   for(int i=-1;i<3;i++)for(int k=0;k<12;k++){
     auto cable=[=](float step){float a=step/12;return P(x,(x>8?7.31:5.69)-1.68*a*(1-a),12.9+(i+a)*23);};
     V a=cable(k);
     m.rod(a,cable(k+1),.016,ink,5,-1,WIRE);
     if(k%3==0&&x<8)m.rod(a,P(x,4.88,a.z),.009,ink,4,-1,WIRE);
   }
   if(x<8)for(int i=0;i<48;i++){
      float z=12.9f+(i-12)*23.f/12;
      m.rod(P(x,4.88,z),P(x,4.88,z+23.f/12),.019,ink,6,-1,WIRE);
   }
 }
 V b=P(.62,-1,28);
 m.rod(b,b+Y*4.8f,.091,steel);
 m.box(b+Y*4.46f,P(.62,1.36,.38),ink);
 for(int i=0;i<3;i++){V q=b+P(0,4.88-.42*i,-.23);
   m.box(q+Y*.155f,P(.38,.035,.53),ink);
   m.rod(q,q-Z*.13f,.142,ink,16);
   m.box(q-Z*.134f,P(.184,.184,.013),i==2?P(3,.14,.045):steel*.4f,i==2?RED:BASE);
 }
 for(int i=0;i<55;i++){
   float x=i<26?rnd(18,34):rnd(-19,-11);
   tree(m,P(x,-1,rnd(-3,67)),P(rnd(-.68,.68),rnd(2.3,5.1),rnd(-.71,.7)),rnd(.12,.29),6);
 }
 for(int i=0;i<18;i++){
   float x=i<9?37:-19,z=(i%9)*9,h=rnd(6,11);V c=rgb(0x72584b)*rnd(.75,1.12);
   m.box(P(x,h/2-1,z),P(9,h,8.88),c,CONCRETE);
   m.box(P(x+2,h,z+2),P(.72,3,.79),c,CONCRETE);
   for(float s:{-1.f,1.f}){
     m.block(P(x+s*2.34,h-.11,z),P(4.75,-s*2.44,0),Y*.24f,Z*9.23f,ink);
     for(int j=0;j<4;j++)for(int k=0;k<2;k++)
      m.box(P(x+s*4.52,1.21+3.08*k,z-3+j*2),P(.08,1.6,1.04),rnd()<.13?bulb*.75f:ink,WINDOW);
   }
 }
}
