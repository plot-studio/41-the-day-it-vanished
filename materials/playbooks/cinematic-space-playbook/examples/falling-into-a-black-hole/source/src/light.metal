#include <metal_stdlib>
using namespace metal;
constant float PI = 3.141592653589793, TAU = 6.283185307179586;
constant float3 W = float3(1);
struct U { float width,height,t,index,count,frame,rx,ry; };
typedef texture2d<float,access::sample> Map;
constexpr sampler skyFilter(coord::normalized, s_address::repeat,t_address::clamp_to_edge, filter::linear,mip_filter::linear);
constexpr sampler linearEdge(coord::normalized,address::clamp_to_edge,filter::linear);
constexpr sampler table(coord::pixel,address::clamp_to_edge,filter::linear);
float sq(float x){return x*x;}
float bell(float x){return exp(-x*x);}
float S(float a,float b,float t){return smoothstep(0.f,1.f,(t-a)/(b-a));}
float2 rot(float2 v,float a){return float2(cos(a)*v.x-sin(a)*v.y,sin(a)*v.x+cos(a)*v.y);}
uint hash(uint a){a^=a>>16;a*=0x7feb352du;a^=a>>15;a*=0x846ca68bu;return a^(a>>16);}
float rand1(uint a){return float(hash(a))*(1.f/4294967296.f);}
float4 dice(uint a){return float4(rand1(a),rand1(a+1289),rand1(a+4345),rand1(a+9471));}
float n3(float3 p){
    uint3 i=as_type<uint3>(int3(floor(p)));
    float3 f=fract(p);f=f*f*(3-2*f);uint a=i.x+11317u*i.y+158353u*i.z;
    float4 n=mix(float4(rand1(a),rand1(a+11317),rand1(a+158353),rand1(a+169670)),
                 float4(rand1(a+1),rand1(a+11318),rand1(a+158354),rand1(a+169671)),f.x);
    return mix(mix(n.x,n.y,f.y),mix(n.z,n.w,f.y),f.z)*2-1;
}
float clouds(float3 p,int levels){
    float a=.54,v=0;
    for(int j=0;j<levels;++j){
        v+=a*n3(p);p=2.083f*float3(.8f*p.y+.6f*p.z,.8f*p.z-.6f*p.y,p.x)+4.34f;a*=.59f;
    }
    return v;
}
float3 stars(float2 px,int pitch,uint seed,float dens,float power){
    float2 xy=px/float(pitch);
    int2 cell=int2(floor(xy));float3 c=0;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        int2 idx=cell+int2(i,j);
        uint k=uint(idx.x&(8192/pitch-1))+uint(idx.y)*16273u+seed;
        float4 v=dice(k);if(v.z>dens)continue;
        float2 d=(fract(xy)-float2(i,j)-v.xy)*float(pitch);
        float r2=dot(d,d);
        float b=pow(v.w,7.f);float color=rand1(k+689);
        float3 hue=mix(float3(.43,.69,1.18),float3(1.15,.72,.39),S(.37,.88,color));
        hue=mix(hue,W,.30);
        float f=exp(-r2/(.48+.64*b))+.031*b*exp(-r2/6.f);
        if(pitch>32)f+=.0038*b*exp(-r2/68.f)+.025*b*(exp(-sq(d.x)*4-sq(d.y)*.055)+exp(-sq(d.y)*4-sq(d.x)*.055));
        c+=hue*power*(.04+b)*f;
    }
    return c;
}
// HDR sky atlas. Dust is a separate obscuring medium in front of the distant luminous gas.
kernel void backdrop(texture2d<float,access::write> out [[texture(0)]],uint2 g [[thread_position_in_grid]]){
    float2 px=float2(g)+.5;
    float lon=(px.x/8192.f-.5)*TAU,lat=(px.y/4096.f-.5)*PI;
    float3 d=float3(sin(lon)*cos(lat),sin(lat),-cos(lon)*cos(lat));
    float3 p=d*4.0+float3(7.2,3.3,-2.2);
    float3 w=float3(clouds(p.yzx,5),clouds(p+13.,5),clouds(p.zxy-3.,5));
    p+=.65*w;
    float a=clouds(p*2.4,7);
    float b=clouds(p*5.8+1.6*a,7);
    float c=clouds(p*14.+1.9*b,6);
    float z=dot(d,normalize(float3(.8,-.46,.095)))+.135*w.x+.065*a;
    float band=bell(z*3.7),ridge=bell(z*11.f);
    float dust=S(-.42,.38,clouds(p*3.3+1.1,7)+.45*b+.20*c+.24)*(.25+.75*bell((z-.057)*8.8));
    float v=exp2(2.65*a+1.23*b+.65*c);
    float fil=bell((b+.35*a-.08)*5.0);
    float3 light=mix(float3(.037,.152,.37),float3(.31,.62,.93),S(-.45,.63,a+b));
    float fog=clouds(p*39.+c*2.7,5);
    float dustLanes=clouds(p*11.1+float3(a,b,c),6);
    float3 cloud=light*(.003+.064*band+.235*ridge)*v*(.66+.46*fil);
    cloud+=float3(.52,.265,.149)*(.0015+.091*bell((z+.105+.022*c)*12.f))*exp2(2.7*b+1.7*c);
    cloud*=exp2(-4.32*dust+fog*.92+dustLanes*1.2);
    cloud+=float3(.061,.113,.216)*band*bell((a+.35*c)*12.)*exp2(1.6*fog+1.4*b-3.*dust)*.22;
    cloud+=float3(.00083,.0019,.004)*(.4+1.15*band)*exp2(1.6*w.z);
    float den=(.14+.67*band+.18*ridge)*(.93-.65*dust)*cos(lat);
    float3 points=stars(px,4,521u,den,.22)+stars(px,2,85733u,.11*den,.22)+stars(px,16,78544u,.15+den*.71,1.65)
                 +stars(px,64,154568u,.19+den*.51,15.5);
    out.write(float4(cloud*1.18+points*1.14,1),g);
}
// Cylindrical turbulence tiled exactly around the azimuth, with logarithmic radial coordinate.
float n2(float2 p,int period){
    int2 q=int2(floor(p));float2 f=fract(p);f=f*f*(3.-2.*f);
    uint a=uint(q.x&(period-1))+uint(q.y)*11317,b=uint((q.x+1)&(period-1))+uint(q.y)*11317;
    return mix(mix(rand1(a),rand1(b),f.x),mix(rand1(a+11317),rand1(b+11317),f.x),f.y)*2.-1.;
}
float f2(float2 p,int period,float freq,int count){
    float a=.59,v=0;p*=float2(float(period),freq);
    for(int i=0;i<count;i++){v+=a*n2(p,period);p=2.f*p+float2(31.3,46.7);period*=2;a*=.57;}
    return v;
}
kernel void plasma(texture2d<float,access::write> out [[texture(0)]],uint2 g [[thread_position_in_grid]]){
    float2 p=(float2(g)+.5)/4096.f;
    float a=f2(p,8,12.,7),b=f2(p+6.78,16,38.,6);
    float2 q=p+float2(.042*a+.016*b,.008*b+.015*a);
    float eddy=f2(q,32,106.,6);
    q+=float2(.012*eddy,.0045*eddy);
    float coarse=f2(q,8,56.,7);
    float fine=f2(q+float2(2.1,.57),32,227.,5);
    float detail=f2(q+.57,128,520.,4);
    float strand=f2(p+float2(0,.0017*b+.00047*fine),8,325.,4);
    float w=f2(p+float2(.9,.69),4,116.,5);
    float fil=bell((fine+.27*detail-.18)*7.)-.24;
    float plumes=f2(q+float2(-.2,1.3),64,130.,6);
    out.write(float4(.6*a+.68*coarse+.42*eddy+.40*fine+.24*detail,
                    .88*strand+.86*w+.36*fil,.72*plumes+.55*eddy+.65*fine+.23*fil,
                    .73*b+.58*a+.39*detail),g);
}

struct Shot {float t,R,elev,az,yaw,pitch,roll,lens,ev;};
// Angles in degrees. R is the effective viewpoint in Schwarzschild radii.
// The last act compresses the sky as a visual metaphor, not a solution inside the horizon.
constant Shot path[]={
 {0,    16.2, 13.,  -5,  1.6,   -1.3, 29, .398, 1.10},
 {2.8,  11.95, 7.65, 3,   -.5,  -1.15, 12, .361, 1.0},
 {5.9,   8.42, 1.52,19,  -1.35,  -1.9, -9, .393, .87},
 {7.3,   7.25, 3.4, 30,  -3.95, -5.3, -23, .417, .78},
 {9.9,   5.24, 8.3, 56,  -17.1, -6.,  -33, .48, .54},
 {11.7,  3.72, 14,  86,  -35.8, 2.0,  -14, .448,.48},
 {13.55, 2.68, 19, 112,  -56,   8.0,   14, .34, .68},
 {14.9,  2.02, 21, 141,  -73,   8,   34, .413, .8},
 {16.4,  1.45,18, 162, -101,    6,   57, .52, .84},
 {18.0,  1.133,13,185, -145,    3,   76, .56, 1.03},
 {19.7,  1.026,9, 202, -178,    0,   94, .57, 1.16},
 {21.0,  1.006,7, 217, -180,    0,  114, .58, 1.35},
 {22.0,  1.002,4, 227, -180,    0,  130, .58, 1.45},
 {22.8,  1.00008,4,237,-180,    0,  155, .58, 1.72},
 {24.0,  1.00006,4,241,-180,    0,  162, .58, 1.72}
};
float slope(float x,float y){return x*y<=0.f?0.f:2*x*y/(x+y);}
float spline(float a,float b,float c,float d,float ta,float tb,float tc,float td,float t){
    float h=tc-tb,u=saturate((t-tb)/h),m=c-b;
    float left=ta==tb?m:slope(h*(b-a)/(tb-ta),m);
    float right=td==tc?m:slope(m,h*(d-c)/(td-tc));
    return mix(b,c,u*u*(3.-2.*u))+u*(1.-u)*((1.-u)*left-u*right);
}
Shot camera(float time){
    int last=int(sizeof(path)/sizeof(Shot))-1;
    int n=0;while(n<last-1&&time>path[n+1].t)n++;
    Shot a=path[max(n-1,0)],b=path[n],c=path[n+1],d=path[min(n+2,last)];
    #define KEY(v) spline(a.v,b.v,c.v,d.v,a.t,b.t,c.t,d.t,time)
    float R=1+exp(spline(log(a.R-1),log(b.R-1),log(c.R-1),log(d.R-1),a.t,b.t,c.t,d.t,time));
    return Shot{time,R,KEY(elev)*PI/180,KEY(az)*PI/180,KEY(yaw)*PI/180,KEY(pitch)*PI/180,KEY(roll)*PI/180,KEY(lens),KEY(ev)};
    #undef KEY
}
// One ray plane per incidence angle. Integrate the null orbit u'' + u = 3u^2/2
// with RK4, u=Rs/r. All screen azimuths can use the same radial solution.
float2 rhs(float2 y){return float2(y.y,y.x*(1.5*y.x-1));}
kernel void integrate(constant U& u [[buffer(0)]],texture2d<float,access::write> paths [[texture(0)]],
                      texture2d<float,access::write> escape [[texture(1)]],uint j [[thread_position_in_grid]]){
    float R=camera(u.t).R;
    float angle=(j+.5f)*PI/8192.f;
    float2 y=float2(1/R,cos(angle)*sqrt(1.-1./R)/(R*sin(angle)));
    float h=PI/128.f,exitAngle=0.f,endAngle=3*PI;
    for(int k=0;k<=384;k++){
        paths.write(float4(y.x),uint2(j,k));
        float2 a=rhs(y),b=rhs(y+.5*h*a),c=rhs(y+.5*h*b),d=rhs(y+h*c);
        float2 next=y+h/6.f*(a+2*b+2*c+d);
        if(next.x<=0||next.x>=1){
            endAngle=(k+saturate((y.x-(next.x<0?0.f:1.f))/(y.x-next.x)))*h;
            if(next.x<0)exitAngle=endAngle;
            if(k<384) paths.write(float4(next.x),uint2(j,k+1));
            break;
        }
        y=next;
    }
    escape.write(float4(exitAngle,endAngle,0,0),uint2(j,0));
}
float3 skyLight(Map sky,float phi,float3 radial,float3 tangent,float fp){
    if(phi<=.000001)return 0;
    float3 d=cos(phi)*radial+sin(phi)*tangent;
    float2 xy=float2(atan2(d.x,-d.z)/TAU,asin(clamp(d.y,-1.f,1.f))/PI)+.5;
    float3 field=sky.sample(skyFilter,xy,level(max(0.f,log2(fp*1304.f)))).rgb;
    // A single distant hot star near conjunction. The rays themselves generate its multiple images.
    float separation=length(d-normalize(float3(-.051,-.127,-.99)));
    float psf=sqrt(sq(.0014)+sq(.43*fp));
    float point=31.*sq(.0014/psf)*bell(separation/psf);
    float halo=.63*bell(separation/.007)+.055*bell(separation/.039);
    return field+float3(.39,.69,1.)*(point+halo);
}
float3 thermal(float x){
    float3 rust=float3(1,.061,.012),amber=float3(1,.301,.081);
    float3 c=mix(rust,amber,S(-.23,.68,x));
    c=mix(c,float3(1,.796,.52),S(.60,1.14,x));
    return mix(c,float3(.48,.83,1.23),S(1.06,1.45,x));
}
float4 emission(Map disk,float r,float theta,float t,float side,float z,float lod,float crossAngle){
    float l=log(r/3.);
    float omega=.53*pow(3.f/r,1.45);
    float a=theta-omega*(t-7.5);
    float2 p=float2((a+.18*l)/TAU,.15+l*.355);
    float4 n=disk.sample(skyFilter,p+float2(.002,.001)*z,level(lod));
    float4 m=disk.sample(skyFilter,float2((a+.25*omega*t)/TAU+.414,.14+l*.374+.0008*t),level(lod+.6));
    float4 v=disk.sample(skyFilter,float2((theta-.86*omega*(t-6.1)+.07*l)/TAU*4.,.42+l*.82+.0011*z),level(lod+.3));
    float cloud=n.x*.97+n.y*.48+.45*n.z+.6*m.x+.29*m.y+.58*v.z+.51*v.w;
    float flare=S(.35,1.27,n.w+.65*m.z);
    float inner=S(2.68+.12*n.x,3.69+.24*m.x,r),outer=S(13.6,7.0,r);
    float shape=inner*outer*pow(3.5/r,3.78);
    float shift=1./(1.+side*.52*sqrt(3./r));
    float heat=.82-.82*l+.215*cloud+.78*log(shift)+.25*flare;
    float intensity=shape*exp2(2.36*cloud-.52)*pow(shift,2.42)*(.68+1.48*flare);
    float3 color=thermal(heat)*intensity*.92;
    float alpha=inner*outer*saturate(1.07+.64*n.x+.3*m.w);
    if(z!=0){
        float puff=n.z+.72*m.x+.68*n.w+.53*v.x+.35*v.z;
        float h=abs(z);
        float osc=S(-.23,1.5,puff);
        float density=exp(-h*(1.24-.77*osc));
        float dusty=exp2(.62*puff)*density;
        color=(.10*color+thermal(heat-.3)*pow(shift,1.5)*shape*(.11+.52*osc))*dusty;
        alpha*=.35*dusty;
    }
    return float4(color*min(1.8,.78+.16/max(.08,crossAngle)),alpha);
}
float3 rotateY(float3 p,float a){p.xz=rot(p.xz,-a);return p;}
// Speculative last view: integrate twisting, inward-streaming sheets of light
// in a logarithmic volume around the receding image of the outside universe.
float3 tidal(Map disk,float angle,float radius,float t,float seed,float px){
    float begin=S(16.9,19.7,t);
    if(begin<=0||radius<.55)return 0;
    float fall=t-18;
    float l=log(radius);
    float energy=begin*(1.+S(19.3,22.55,t)*5.)*S(22.88,22.62,t);
    float speed=.46*fall+.09*fall*fall;
    float3 sum=0;
    float lod=max(0.f,log2(px*463.f));
    for(int i=0;i<9;i++){
        float h=(i+seed)/9.f;
        float arc=l+.05-.48*h*h;
        float a=angle/TAU+.014*sin(angle+.5*l)-.037*fall+.043*arc-.085*sin(arc*1.7+2.*h)+.18*h;
        float2 q=float2(a*2.+.16*h,.36+.046*(arc+speed)+.17*h);
        float4 haze=disk.sample(skyFilter,q,level(lod+1.1));
        float2 warp=float2(.008*haze.z,.018*haze.w);
        float4 m=disk.sample(skyFilter,float2(a*4.+.1*arc+.3*h,.47+.064*(arc+speed*.76))+warp,level(lod+.15));
        float fiber=bell((m.z+.51*haze.z)*8.)*.60+.18;
        float density=exp2(3.15*haze.x+1.39*m.x+1.03*m.z)*fiber;
        float3 color=mix(float3(.041,.292,.61),float3(.55,.74,1.),S(.2,1.2,m.w+.42*haze.x));
        color=mix(color,float3(1.,.35,.055),.52*S(.43,1.22,haze.y+m.y));
        float weight=S(-.13,.085,arc)*exp(-max(0.f,arc)*(1.52+.88*h));
        sum+=color*weight*density*(.62+.38*bell((h-.39)*3.));
    }
    // Magnetically inspired filaments riding the diffuse sheets.
    float drift=.018*sin(angle+.69*fall+l)+.012*sin(3.*angle-.34*fall-.51*l);
    float winding=angle/TAU+.11*l-.063*fall+.048*sin(4.1*l-.86*t)+drift;
    float2 xy=float2(winding*2.,.22+.085*l+.055*fall+.36*drift);
    float4 fog=disk.sample(skyFilter,xy,level(lod+1.3));
    float4 fine=disk.sample(skyFilter,float2(6.*winding+.02*fog.z,.29+.027*l+.04*fall),level(lod+.3));
    float edge=bell((fine.z+.55*fog.z)*6.5);
    float beams=S(-.07,.17,l)*exp(-l*1.66)*exp2(1.7*fog.x+1.5*fine.w+1.8*fine.x);
    sum+=float3(.19,.38,.65)*beams*(edge+.29)*2.1;
    return energy*sum*.026;
}
float3 trace(Map sky,Map disk,Map paths,Map escape,Shot cam,float2 coord,float px,float jitter){
    float t=cam.t;
    float2 p=rot(coord,-cam.roll);
    float3 ray=normalize(float3(p,1));
    ray.yz=rot(ray.yz,-cam.pitch);ray.xz=rot(ray.xz,-cam.yaw);
    float2 td=ray.xy/max(.0000001f,length(ray.xy));
    float alpha=atan2(length(ray.xy),ray.z);
    float j=alpha*(8192.f/PI);
    float3 radial=rotateY(float3(0,sin(cam.elev),cos(cam.elev)),cam.az);
    float3 tangent=rotateY(float3(td.x,td.y*cos(cam.elev),-td.y*sin(cam.elev)),cam.az);
    float2 ends=escape.sample(table,float2(j,.5)).rg;float exitPhi=ends.x;
    float crit=asin(min(.99999994f,2.59807621f*sqrt(1-1/cam.R)/cam.R));
    if(cam.R<1.5)crit=PI-crit;
    float delta=alpha-crit;
    float magnify=1.+.9*crit/(abs(delta)*(abs(delta)+crit)+.00001);
    float3 bg=skyLight(sky,exitPhi,radial,tangent,px*min(magnify,50.f)*.44);
    if(delta<0.f)bg=0;
    float3 light=0;float transmit=1;
    float phi=atan2(radial.y,-tangent.y);
    float tilt=max(.0001,length(float2(radial.y,tangent.y)));
    float b=sin(alpha)*cam.R/sqrt(1-1/cam.R);
    for(int k=0;k<3;k++){
        float root=phi+k*PI;
        if(root>exitPhi+.8&&exitPhi>0)break;
        if(k>0&&exitPhi==0)break;
        int count=(k==0?5:2);
        for(int plane=-count;plane<=count;plane++){
            float z=plane==0?0.f:float(plane)+.93f*jitter;
            float hit=root+asin(clamp(.0098*z/tilt,-1.f,1.f));
            if(abs(.0098*z)>tilt||hit<=0||hit>=ends.y-.0004)continue;
            // The disk lives outside the photon sphere, only the inbound crossing can occult the shadow.
            if(exitPhi==0&&(cam.R<2.59||hit>1.65))continue;
            float inv=paths.sample(table,float2(j,hit*(128.f/PI)+.5)).r;
            if(inv<.0625||inv>.385)continue;
            float r=1.f/inv;
            float3 x=cos(hit)*radial+sin(hit)*tangent;
            float ang=atan2(x.x,x.z);
            float side=clamp(td.x*cos(cam.elev)*b*sqrt(1-inv)*inv,-1.f,1.f);
            float footprint=px*max(.17,cam.R*inv)*(.38+.22/tilt);
            if(k>0||hit>1.65)footprint=max(footprint,px*magnify*.42);
            float lod=max(0.f,log2(footprint*678.f));
            float4 gas=emission(disk,r,ang,t,side,z,lod,tilt*inv*b);
            light+=transmit*gas.rgb;
            transmit*=1-saturate(gas.a);
        }
    }
    float rim=bell(delta/max(.00075f,.00115f*min(1.f,crit*3.f)+px*.26f));
    float3 photon=thermal(.71-.29*td.x)*rim*1.65*sq(1.-td.x*.51);
    float shift=S(13.8,19.9,t);
    float surge=bell((t-5.93)/.69);
    float3 gas=light*(1.+1.27*surge)+transmit*photon;
    float3 cooled=float3(.34*gas.r+.32*gas.b,.51*gas.r+.55*gas.g,gas.r*.93+gas.b*.4);
    gas=mix(gas,cooled,shift);
    bg*=1.+shift*3.6;
    float3 world=(gas+transmit*bg)*cam.ev;
    float mist=bell((t-5.94)/.56);
    world+=float3(.5,.18,.034)*mist*.17*exp(-abs(ray.y)*9.);
    float aperture=PI-crit;
    float radius=(PI-alpha)/max(.0001,aperture);
    if(t>16.9){
        float3 veil=tidal(disk,atan2(td.y,td.x),radius,t,jitter+.5,px/max(.02,PI-alpha));
        float edge=exp(-abs(radius-1.)*13.);
        world+=veil+float3(.19,.47,.86)*edge*.063*S(17.,20.,t);
    }
    return world;
}
kernel void scene(constant U& u [[buffer(0)]],Map sky [[texture(0)]],Map disk [[texture(1)]],
                  Map paths [[texture(2)]],Map escape [[texture(3)]],
                  texture2d<float,access::read_write> film [[texture(4)]],uint2 g [[thread_position_in_grid]]){
    float2 q=(float2(g)+.5+float2(u.rx,u.ry)-float2(u.width,u.height)*.5)*float2(1,-1)/u.width;
    Shot cam=camera(u.t);
    float jitter=fract(rand1(g.x+g.y*22003u)+u.index*.618034)-.5;
    float3 col=trace(sky,disk,paths,escape,cam,q*cam.lens*2.,cam.lens*2./u.width,jitter);
    // Terminal collapse and the short exposure tail of the last point of light.
    float t=u.t;
    if(t>20.4){
        float r=length(q);
        float surge=S(20.4,22.79,t);
        col*=1.+surge*(.45+4.*S(22.,22.76,t));
        col*=S(22.85,22.76,t);
        float peak=bell((t-22.775)/.088);
        float life=S(22.45,22.77,t)*exp(-max(0.f,t-22.80)*4.7);
        float core=.0021+.006*peak;
        float3 fire=float3(.58,.8,1.);
        col+=fire*(bell(r/core)*65.*life+.054*life/(sq(r/.052)+.019));
        col+=float3(.51,.71,1.)*peak*(.086+.53*exp(-r*5.5)+
              .54*exp(-abs(q.y)*96.-abs(q.x)*5.7));
        col*=S(23.95,23.38,t);
    }
    float3 old=0;if(u.index>0)old=film.read(g).rgb;
    film.write(float4(old+min(48.f,max(0.f,col))/u.count,1),g);
}

// Multiscale veiling glare, sensor halation and a faint horizontal diffraction tail.
float3 tent(Map im,float2 uv,float2 h){
    float3 c=0;
    for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
        c+=im.sample(linearEdge,uv+float2(x,y)*h).rgb*float((2-abs(x))*(2-abs(y)));
    }
    return c*.0625;
}
kernel void reduceBloom(constant U& u [[buffer(0)]],Map high [[texture(0)]],
            texture2d<float,access::write> low [[texture(1)]],uint2 g [[thread_position_in_grid]]){
    float2 s=1./float2(low.get_width(),low.get_height()),uv=(float2(g)+.5)*s;
    float3 c=tent(high,uv,s*.59);
    if(u.index<1.5)c=c*smoothstep(.025f,.48f,max(c.r,max(c.g,c.b)));
    low.write(float4(c,1),g);
}
kernel void spreadBloom(constant U& u [[buffer(0)]],Map high [[texture(0)]],Map low [[texture(1)]],
            texture2d<float,access::write> out [[texture(2)]],uint2 g [[thread_position_in_grid]]){
    float2 s=1./float2(out.get_width(),out.get_height()),uv=(float2(g)+.5)*s;
    float3 c=high.read(g).rgb+tent(low,uv,s*1.36)*.895;
    out.write(float4(c,1),g);
}
float3 curve(float3 v){
    v=max(0.f,v-.0019);
    float3 c=(v*(2.51*v+.082))/(v*(2.43*v+.59)+.19);
    return pow(saturate(c),float3(.4545));
}
kernel void grade(constant U& u [[buffer(0)]],Map film [[texture(0)]],Map bloom [[texture(1)]],
       Map bright [[texture(2)]],Map wide [[texture(3)]],device uchar4 *dest [[buffer(1)]],uint2 g [[thread_position_in_grid]]){
    float2 size=float2(u.width,u.height),uv=(float2(g)+.5)/size,d=uv-.5;
    float3 c=film.read(g).rgb;
    float2 shift=d*dot(d,d)*.0016;
    c.r=film.sample(linearEdge,uv+shift).r;c.b=film.sample(linearEdge,uv-shift).b;
    float3 glow=bloom.sample(linearEdge,uv).rgb;
    float3 streak=0;
    for(int i=-8;i<=8;i++)streak+=bright.sample(linearEdge,uv+float2(i*.016,0)).rgb*exp(-.21*abs(float(i)));
    float flare=bell((u.t-5.9)/.56)+.4*bell((u.t-11.85)/.68);
    c+=glow*float3(.065,.051,.045)+(.00263+flare*.009)*streak*float3(.48,.7,1.0);
    c+=wide.sample(linearEdge,uv).rgb*float3(.037,.021,.012);
    c*=1.-1.04*dot(d,d);
    c=curve(c*.84);
    float grain=rand1(g.x+g.y*8192+uint(u.frame)*463721u)+rand1(g.y+g.x*5309+uint(u.frame)*645391u)-1;
    c+=.008*grain+.005;
    c*=S(23.94,23.56,u.t);
    dest[g.x+g.y*uint(u.width)]=uchar4(uchar3(saturate(c)*255+.5),255);
}
