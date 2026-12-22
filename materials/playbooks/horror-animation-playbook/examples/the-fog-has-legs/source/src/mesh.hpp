// World units are metres. +Y is up, +Z goes down the line and +X crosses the rails.
#pragma once
#include <simd/simd.h>
#include <vector>
#include <algorithm>
#include <cmath>
#include <random>
#include <cstdio>
#include <cstdlib>
using namespace std;
using V=simd_float3;using UV=simd_float2;using V4=simd_float4;
V P(float x,float y,float z){return {x,y,z};}
const V X=P(1,0,0),Y=P(0,1,0),Z=P(0,0,1),O=P(0,0,0),white=P(1,1,1);
const float kPi=M_PI,tau=2*kPi,deg=kPi/180;
float sat(float f){return clamp(f,0.f,1.f);}
float sm(float a,float b,float t){float k=sat((t-a)/(b-a)); return k*k*(3-2*k);}
float gauss(float x){return expf(-x*x);}
template<class T>T lerp1(T a,T b,float k){return a+(b-a)*k;}
V unit(V v){return v/sqrtf(max(1.e-12f,simd_dot(v,v)));}
V cross3(V v,V w){return simd_cross(v,w);}
V rgb(int hex){return P(hex>>16,(hex>>8)&255,hex&255)/255.f;}
mt19937 rng;
float rnd(float a=0,float b=1){return a+(b-a)*float(rng()/4294967296.);}
struct Vertex {V p,n,c;UV uv;float mat,ao;};
enum {BASE,CONCRETE,METAL,TIMBER,LIGHT,SKIN,SIGN,RAIL,EARTH,GLASS,WINDOW,STONE,RED,THREAD,WIRE,LEAF,MOTE,MANTLE};
struct Mesh{
 vector<Vertex> v;vector<unsigned> idx;
 void tri(unsigned a,unsigned b,unsigned c){idx.insert(idx.end(),{a,b,c});}
 void connect(unsigned k,int n){tri(k,k+1,k+n);tri(k+n,k+1,k+n+1);}
 void quad(V p,V a,V b,V c,float mat=BASE,float line=-1,float ao=1){
    V n=unit(cross3(a,b));unsigned j=v.size();
    for(int i=0;i<4;i++){float u=i&1,w=i>>1;
      v.push_back({p+a*(u-.5f)+b*(w-.5f),n,c,{u,line<0?w:(line+.01f+.98f*w)/8},mat,ao});}
    connect(j,2);
 }
 void block(V p,V a,V b,V d,V c,float mat=BASE){
    for(int s:{-1,1}){quad(p+a*(s*.5f),b,d*s,c,mat);quad(p+b*(s*.5f),d,a*s,c,mat);quad(p+d*(s*.5f),a,b*s,c,mat);}
 }
 void box(V p,V size,V c,float m=BASE){block(p,X*size.x,Y*size.y,Z*size.z,c,m);}
 void beam(V p,V e,float r,V c,float m=METAL,float h=0){
    V f=unit(e-p),a=unit(cross3(abs(f.y)<.91?Y:Z,f)),b=cross3(f,a);
    block((p+e)*.5f,a*r,b*(h>0?h:r),e-p,c,m);
 }
 void rod(V p,V e,float r,V c,int count=8,float r2=-1,float mat=METAL){
    V f=unit(e-p),a=unit(cross3(abs(f.y)<.91?Y:Z,f)),b=cross3(f,a);
    if(r2<0)r2=r;
    unsigned j=v.size();
    for(int i=0;i<=count;i++){float q=tau*i/count;V n=a*cosf(q)+b*sinf(q);
      v.push_back({p+n*r,n,c,{0,0},mat,1});v.push_back({e+n*r2,n,c,{1,1},mat,1});
      if(i)connect(j+2*i-2,2);
    }
 }
 // A continuous surface with normals from neighbouring rings.
 template<class F>void surface(int rings,int sides,F point){
    unsigned start=v.size(),stride=sides+1;
    for(int i=0;i<=rings;i++) for(int j=0;j<=sides;j++){
      if(i&&j)connect(v.size()-stride-1,stride);
      v.push_back(point(float(i)/rings,tau*j/sides));
    }
    for(int i=0;i<=rings;i++) for(int j=0;j<=sides;j++){
       int k=start+i*stride+j;
       V a=v[k+(i<rings?stride:0)].p-v[k-(i?stride:0)].p;
       V b=v[k+(j==sides?1-sides:1)].p-v[k+(j?-1:sides-1)].p;
       v[k].n=unit(cross3(b,a));
    }
 }
};
struct Frame {
 V eye,right,up,forward;
 V4 film; // vertical tangent, story time, exposure, lamp voltage
 V4 jitter; // x,y pixel phase in clip space, width, height
 V4 lamps[12];
 V body,foot;
};
