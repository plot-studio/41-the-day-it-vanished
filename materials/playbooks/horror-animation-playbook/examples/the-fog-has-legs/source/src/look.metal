#include <metal_stdlib>
using namespace metal;
struct Vertex {float3 p,n,c;float2 uv;float mat,ao;};
struct Frame {float3 eye,right,up,forward;float4 film,jitter,lamps[12];float3 body,foot;};
enum {BASE,CONCRETE,METAL,TIMBER,LIGHT,SKIN,SIGN,RAIL,EARTH,GLASS,WINDOW,STONE,RED,THREAD,WIRE,LEAF,MOTE,MANTLE};
struct Hit{float4 position [[position]];float3 p,n,c;float2 uv;float mat [[flat]];float ao;};
constant float aspect=.5625;
constant float3 warm=float3(1.,.64,.293);
constexpr sampler wrap(filter::linear,address::repeat);
constexpr sampler edge(filter::linear,address::clamp_to_edge);
float bell(float d){return exp(-d*d);}
float n3(texture3d<float> nt,float3 p){return nt.sample(wrap,p/64.,level(0)).r;}
float fb(texture3d<float> nt,float3 p){
 return .49*n3(nt,p)+.27*n3(nt,p*2.13)+.14*n3(nt,p*4.42)+.07*n3(nt,p*9.35)+.03*n3(nt,p*19.1);
}
// Cold sky with a narrow pre-sunrise glow beyond the tracks.
float3 sky(float3 d,float t,texture3d<float> nt){
 float3 at=d*4.2+float3(t*.026,2.13,1);
 float cloud=fb(nt,at+fb(nt,at*.63)*1.34);
 float lobe=pow(saturate(dot(d,normalize(float3(.43,.24,.82)))),6.);
 float h=saturate(d.y);
 // A break in the cloud deck keeps the upper silhouette clear of the charcoal sky.
 float gap=pow(saturate(dot(d,normalize(float3(.385,.845,.356)))),9.);

 float3 horizon=float3(.246,.321,.405),top=float3(.151,.209,.282);
 return mix(horizon,top,h)+gap*float3(.107,.122,.127)+(.20+.13*h)*(cloud-.49)+lobe*float3(.167,.169,.161);
}
float3 mist(float3 col,float3 ray,float dist,float3 p,constant Frame& f,texture3d<float> nt,float hollow){
 float t=f.film.y;
 float3 slip=float3(-.54*t,4.2,.078*t);
 float veil=0,bed=0;
 // Optical depth from a slow upper current and much faster mist on the ballast.
 for(int i=0;i<10;i++){
   float3 q=f.eye+ray*(dist*(.05+.1*i));
   float a=n3(nt,q*float3(.076,.153,.069)+slip*float3(.106,.16,.11));
   float b=n3(nt,q*float3(.152,.405,.109)+slip*.23+a*.53);
   float bank=smoothstep(.28,.83,a*.68+b*.32);
   float nearTrack=smoothstep(-1.,3.,q.x)*(1.-smoothstep(7.,12.,q.x));
   float g=n3(nt,q*float3(.32,1.04,.19)+slip*.58);
   float low=bell((q.y-.04-.45*b)/(.5+.77*a));
   bed+=low*(.2+.8*nearTrack)*smoothstep(.25,.82,g*.74+b*.26);
   veil+=(.006+.031*bank*bank+.010*smoothstep(12.,37.,q.z)+.024*smoothstep(13.,24.,q.y));
 }
 float tau=(dist*.1)*(veil+.117*bed);
 float3 farNoise=p*float3(.061,.186,.039)+slip*.135;
 float plume=fb(nt,farNoise);
 float back=(1.-smoothstep(4.,17.,p.x))*smoothstep(26.,56.,p.z);
 tau+=back*(.73+1.63*plume);
 tau+=smoothstep(19.,37.,p.z)*bell((p.y-3.8-.65*t)/3.2)*.25;

 // Backlit bands at height separate the top of the mantle from the knees.
 tau+=smoothstep(17.,49.,dist)*(.14+.81*smoothstep(.39,.68,plume));
 tau+=smoothstep(16.,35.,p.y)*smoothstep(26.,50.,dist)*1.23;
 tau*=1.-.33*smoothstep(13.,20.,t)*smoothstep(3.,14.,p.y);
 float kick=clamp(t-8.28,0.,4.);
 float edge=distance(p.xz,f.foot.xz);
 tau+=bell((edge-4.5*kick)/3.8)*bell((p.y-.59)/1.9)*bell((kick-.94)/.61)*.51;
 float3 air=sky(ray,t,nt);
 float3 vapor=air*(.97+.11*(plume-.5)-.125*smoothstep(.5,.94,ray.y))+.04*float3(.63,.83,1.)*min(1.,bed);
 // The throat occludes its own sky illumination.
 // The cavity appears near-black only once the veil between it and the camera clears.
 hollow*=.11+.86*smoothstep(12.6,19.4,t);
 float tr=exp(-tau*(1.-.57*hollow));
 return mix(vapor*(1.-.51*hollow),col,tr);
}
float ring(float age,float freq,float loss){
 return sin(max(0.,age)*freq)*exp(-max(0.,age)*loss);
}
float voltage(float3 p,constant Frame& f){
 return p.x<4.?f.lamps[0].w:f.lamps[5].w;
}
float2 waves(float2 p,float t,float2 focus){
 float r=distance(p,focus);
 float wave=sin(r*46.-28.*t)*bell((r-1.65*t)/.31)*smoothstep(0.,.07,t)*exp(-1.47*max(0.,t));
 return (p-focus)/max(.001,r)*wave;
}
vertex Hit scene(uint id [[vertex_id]],constant Frame& f [[buffer(0)]],device const Vertex* vertices [[buffer(1)]]){
 Vertex a=vertices[id];float t=f.film.y;
 if(a.mat==WIRE){
   float z=a.p.z,x=a.p.x;
   float pin=sin((z-12.9)*.136591);
   float dt=.008*abs(z-12.9)+.014*abs(x-8.8);
   float wobble=.039*ring(t-8.36-dt,27.,3.15)+.026*ring(t-13.15-dt,25.,2.46)
     +.047*ring(t-15.44-dt,19.,2.6)+.055*ring(t-18.93-dt,22.,2.8);
   a.p.y+=pin*wobble;
   a.p.x+=pin*.53*wobble*cos(.2*z);
 }else if(a.mat==LEAF){
   float seed=fract(17.43*a.uv.x+5.7*a.uv.y);
   float shift=seed*.5+.022*a.uv.y;
   float v=smoothstep(.26+shift,1.53+shift,t)*.56+smoothstep(8.4+shift,9.23+shift,t);
   float lift=abs(sin(v*5.60999))*(1.-smoothstep(1.44,1.56,v));
   float2 rel=a.p.xz-a.uv;
   float theta=(.8+seed*3.9)*v;
   a.p.xz=a.uv+float2(rel.x*cos(theta)-rel.y*sin(theta),rel.x*sin(theta)+rel.y*cos(theta));
   a.p.xz+=float2(-.44,.54-seed)*v*(.21+.78*seed);
   a.p.y+=lift*(.035+.19*seed);
 }else if((a.mat==METAL||a.mat==LIGHT||a.mat==SIGN)&&a.p.y>0.){
   float amp=.009*ring(t-8.35,35.,4.)+.007*ring(t-13.21,39.,5.)+.018*ring(t-15.53,31.,5.2);
   a.p.x+=amp*smoothstep(0.,5.,a.p.y);
 }
 float3 d=a.p-f.eye;float z=dot(d,f.forward);float2 xy=float2(dot(d,f.right)/aspect,dot(d,f.up))/f.film.x;
 return {float4(xy+f.jitter.xy*z,z-.064,z),a.p,a.n,a.c,a.uv,a.mat,a.ao};
}
fragment half4 shade(Hit h [[stage_in]],constant Frame& f [[buffer(0)]],
 texture3d<float> nt [[texture(0)]],texture2d<float> atlas [[texture(1)]],texture2d<float> reflection [[texture(2)]]){
 bool mirror=f.eye.y<0;
 float3 p=h.p;
 if(mirror&&p.y<.014)discard_fragment();
 float dist=distance(p,f.eye);float3 d=(p-f.eye)/dist;
 int m=int(h.mat+.5);float3 n=normalize(h.n);
 if(dot(n,d)>0)n=-n;
 float3 c=h.c;
 float t=f.film.y, ao=h.ao;
 float3 spec=0;
 float fres=pow(saturate(1.+dot(d,n)),3.);
 bool slab=m==CONCRETE&&p.y>-.015&&p.y<.012&&n.y>.9;
 bool skin=m==SKIN||m==THREAD||m==MANTLE;
 float overhead=bell(length((p.xz-f.body.xz)*float2(.061,.061)));
 float sweep=bell(length((p.xz-f.foot.xz+float2(11.,4.))*float2(.168,.104)));
 float shadePass=bell((p.x+1.8*(p.z-8.)-18.+(t-11.)*5.)/6.3)*smoothstep(10.,14.,t);
 float occult=skin?1.:max(.23,1.-.64*overhead-.56*sweep-.38*shadePass);
 if(m==SIGN)c=atlas.sample(edge,h.uv).rgb*(.91+.14*n3(nt,p*62.));
 if(m==RED&&length((p-f.lamps[9].xyz).xy)>.091)discard_fragment();
 if(m==CONCRETE||m==EARTH||m==STONE){
   float patch=fb(nt,p*1.7),grit=n3(nt,p*138);
   float s=n3(nt,p*24);
   c*=.52+.56*patch+.19*grit+.16*s;
   c*=1.-.27*smoothstep(.64,.92,grit);
   if(slab){
     float x=p.x<4?-p.x:p.x-8;
     float2 screen=h.position.xy/f.jitter.zw;
     float worn=smoothstep(.28,.5,grit*.31+patch*.4+s*.23);
     float seam=min(abs(fract((x-.76)*.81)-.5),abs(fract(p.z*.635)-.5));
     if(x>.765)c*=mix(.44,1.,smoothstep(.0005,.006,seam))*(.8+.2*smoothstep(.0,.04,seam));
     if(x<.128||abs(x-1.022)<.052+.007*(s-.5))
        c=mix(c,x<.16?float3(.88,.865,.8):float3(1.,.719,.143),.34+.65*worn);
     if(x>.365&&x<.754){
       float2 uv=(float2(x,p.z)+.001)*15.;
       float2 a=fract(uv)-.5;
       float bump=length(a);
       c*=1.+(.68*a.y-.19*a.x-.2)*(1.-smoothstep(.29,.37,bump))+.22*bell((bump-.21)*32);
     }
     if(x>1.18&&x<1.465&&abs(p.z-3.68)<1.39){
       float2 uv=float2((p.z-2.29)/2.78,(x-1.18)/.285);
       c=mix(c,float3(.895,.84,.696),atlas.sample(edge,float2(uv.x,(4.-uv.y)/8.)).r*worn);
     }
     float water=smoothstep(.495,.539,patch*.61+fb(nt,p*float3(.92,1,.47))*.39+.034*(s-.5));
     float wet=.047+.112*s+water*.57+.43*fres;
     float2 ripple=(float2(n3(nt,p*float3(7,1,18)),s)-.5)*(.068-.063*water)+.004*(grit-.5);
     float2 rip=waves(p.xz,t-.51,float2(-1.93,3.13))+.7*waves(p.xz,t-1.13,float2(-2.34,4.82));
     rip+=waves(p.xz,t-8.35,float2(-.28,3.25))+waves(p.xz,t-8.46,float2(8.6,10.7));
     rip+=waves(p.xz,t-13.19,float2(9.05,12.6));
     ripple+=rip*.041*water;
     float3 refl=reflection.sample(edge,screen+ripple).rgb;
     c*=.58+.2*patch-.44*water;
     spec+=min(refl,1.2)*wet*.84;c*=1.-.55*wet;
     float2 pole=float2(x-2.99,abs(fract((p.z-5.7)/15.+.5)-.5)*15.);
     ao*=1.-.73*exp(-length(pole)*3.2);
     ao*=1.-.55*exp(-length(float2((x-3.48)*2,max(0.,abs(p.z-9.6)-.83)))*1.67);
     float3 reflected=reflect(d,n);
     for(int k=0;k<9;k++){
       float3 l=f.lamps[k].xyz-p;float len=length(l);
       float3 delta=reflected-l/len;
       float along=dot(delta.xz,normalize(l.xz+.00001));
       float lateral=length(delta.xz-normalize(l.xz+.00001)*along);
       float glint=length(float2(lateral+ripple.x*1.45,delta.y*.41+ripple.y));
       float gate=saturate(dot(reflected,l/len));
       float streak=1.2*bell(glint*22.)+.21*bell(glint*8.1);
       spec+=warm*streak*gate*gate*f.lamps[k].w*(.22+grit+.63*water)*exp(-.052*len);
     }
   }else if(m==CONCRETE)c*=.72+.45*fb(nt,p*float3(8,.61,7));
   if(p.y<-.58)ao*=.62+.33*smoothstep(-1.06,-.79,p.y);
 }else if(skin){
   // Texture coordinates travel with the skin. Wrap both sides of each seam.
   float angle=h.uv.x/(m==MANTLE?4.:1.9);
   float radius=m==MANTLE?5.9:1.78;
   float3 uv=float3(radius*cos(angle),radius*sin(angle),h.uv.y);
   float patch=fb(nt,uv*.99+1.71);
   float3 warped=uv+float3(patch,.6*patch,1.9*patch);
   float tendon=fb(nt,warped*float3(6.,6.,1.21));
   float cell=fb(nt,warped*8.5+1.8*tendon);
   float pore=n3(nt,uv*47.+cell*1.7);
   float fold=smoothstep(.31,.61,tendon+.11*cell);
   float moisture=smoothstep(.39,.67,.51*patch+.33*cell+.16*pore);
   float roughness=.32+.52*(1.-moisture);
   c*=.43+.46*fold+.43*cell+.17*patch;
   c=mix(c,c*float3(.76,.84,.95),smoothstep(.36,.73,patch));
   c*=.82+.29*pore;
   ao*=.65+.35*fold;
   float3 bent=normalize(n+.168*float3(cell-.5,tendon-.5,pore-.5));
   float3 bounced=reflect(d,bent);
   float grazing=pow(saturate(1.+dot(bent,d)),3.);
   float3 key=normalize(float3(-.48,.39,.78));
   float wet=pow(saturate(dot(bounced,key)),mix(74.,9.,roughness));
   float cold=.47*wet+.23*grazing+.095*saturate(bounced.y);
   spec+=float3(.654,.786,.913)*cold*1.35*(.31+.82*moisture)*(.54+.67*pore)*ao*ao;
   if(m==MANTLE&&h.uv.y<8.)spec*=smoothstep(4.,8.,h.uv.y);
 }else if(m==METAL||m==RAIL||m==TIMBER||m==WIRE){
   float wear=fb(nt,p*(m==TIMBER?float3(58.,58.,3.):float3(9.,4.,11.)));
   c*=.57+.67*wear+.19*n3(nt,p*86.);
   if(m==RAIL&&n.y>.8)c=float3(.59,.64,.65)*(.86+.17*wear);
   else if(m!=TIMBER)c=mix(c,float3(.41,.23,.123),smoothstep(.644,.81,wear)*.65);
   spec+=float3(.66,.81,1.)*(.13*fres+.069*pow(saturate(n.y),7.))*(.33+wear);
 }else if(m==GLASS){
   c+=.18*fb(nt,p*float3(8,.84,5));
 }
 float side=dot(n,normalize(float3(.36,.79,.5)));
 float light=.19+.43*saturate(.5+n.y*.5)+.38*saturate(side);
 float3 cold=skin?float3(.54,.671,.803):float3(.319,.427,.579);
 float3 lit=c*light*ao*cold*occult;
 if(skin){
   // Thin, exposed ridges catch skylight even in the self-shadow of the underside.
   float skywrap=(.25+.75*saturate(.5-.5*n.z))*smoothstep(.53,.97,ao);
   lit+=float3(.049,.061,.074)*skywrap*smoothstep(11.,17.,t);
 }
 if(!skin&&m!=STONE){
   for(int i=0;i<9;i++){
     float3 l=f.lamps[i].xyz-p;
     float r2=dot(l,l);
     float cone=smoothstep(-.62,.91,normalize(l).y);
     float energy=(11.9*cone+.41)/(1.1+r2);
     float nl=saturate(dot(n,normalize(l))+.13);
     lit+=c*warm*energy*nl*f.lamps[i].w*ao;
     if(m==RAIL||m==METAL||m==WIRE){
        float nd=dot(normalize(l),reflect(d,n));
        if(m==RAIL&&n.y>.7)spec+=warm*f.lamps[i].w*.29*bell((p.z-f.lamps[i].z*.32)/1.31)*bell((p.x-f.lamps[i].x)/5.9);

        spec+=warm*f.lamps[i].w*(.051*nl+pow(saturate(nd),41.)*.91)*min(1.,energy);
     }
   }
   float roof=bell((p.z-16.)/3.8)*bell((p.x-10.75)/1.32);
   lit+=c*float3(.99,.596,.28)*.56*roof*ao*smoothstep(.02,1.1,p.y);
 }
 if(p.y<.02)lit*=1.-.78*exp(-.77*max(0.,distance(p,f.foot)-1.4));
 lit+=spec*(skin?1.:.62+.38*occult);
 if(m==LIGHT||m==RED||m==WINDOW)lit=c*(m==LIGHT?(.026+.974*voltage(p,f)):(m==WINDOW?.49:1.));
 if(m==MOTE)lit+=float3(.25,.233,.19);
 lit=mist(lit,d,dist,p,f,nt,skin?1.-smoothstep(.06,.65,h.ao):0.);
 return half4(half3(lit),dist);
}
kernel void finish(texture2d<half,access::read> scene [[texture(0)]],texture3d<float> nt [[texture(1)]],
 texture2d<half,access::read_write> accum [[texture(2)]],constant Frame& f [[buffer(0)]],constant uint& sample [[buffer(1)]],uint2 ip [[thread_position_in_grid]]){
 if(any(ip>=uint2(f.jitter.zw)))return;
 float2 xy=(float2(ip)+.5)/f.jitter.zw;
 float2 pos=(xy-.5)*float2(2,-2)-f.jitter.xy;
 float3 d=normalize(f.forward+f.film.x*(f.right*pos.x*aspect+f.up*pos.y));
 float4 src=float4(scene.read(ip));float z=src.a,t=f.film.y;
 float3 c=src.rgb;
 if(z>=149)c=sky(d,t,nt);
 else{
   float occ=0;
   // Nearby nearer surfaces darken creases. Reject large depth jumps.
   float step=clamp(1.12*f.jitter.w/(z*80.),1.,22.);
   for(int i=0;i<16;i++){
      float a=i*2.39996;
      float2 offset=float2(cos(a),sin(a))*(.6+.29*i)*step;
      uint2 q=uint2(clamp(float2(ip)+offset,0.,f.jitter.zw-1.));
      float dz=z-float(scene.read(q).a);
      occ+=smoothstep(.012,.18,dz)*exp(-abs(dz)*1.42);
   }
   c*=1.-.049*occ*exp(-z*.038);
 }
 // Integrate an amber volume below each luminaire, plus a much smaller lens halo.
 for(int i=0;i<10;i++){
   float3 l=f.lamps[i].xyz-f.eye;
   float r=length(l);
   float dist=length(l/r-d);
   bool red=i==9;
   float g=(red?2.5:abs(f.lamps[i].w))*exp(-r*.041);
   float visible=mix(.17,1.,smoothstep(-1.6,.22,z-r));
   float halo=bell(dist*(red?63.:11.3))*.213+bell(dist*5.7)*.028+bell(dist*(red?154.:33.))*.396;
   c+=(red?float3(1,.055,.014):warm)*halo*g*visible;
   if(!red&&dist<.93){
      float3 lamp=l-float3(0,1.27,0);
      float range=clamp(dot(lamp,d),.0,z);
      float3 delta=lamp-range*d;
      float cone=bell(length(delta*float3(.76,.49,.76)));
      float shaft=.179*cone*smoothstep(-2.4,.13,z-range)*smoothstep(-1.7,-.36,delta.y);
      c+=warm*(shaft+.065*bell(length(delta)*.36))*g;
   }
 }
 float vign=1.-.143*dot(pos*float2(.76,1),pos*float2(.76,1));
 c*=f.film.z*vign;
 float y=dot(c,float3(.26,.62,.12));
 c=mix(float3(y),c,.89);
 // A shallow toe holds the wire detail above black. Compress the bright bulbs.
 c=1.115*c-.028+.037*exp(-c*11.);
 float3 shoulder=max(c-.68,0.);
 c=min(c,.68)+.32*(1.-exp(-3.125*shoulder));
 c=clamp(c,.013,1.);
 if(sample>0)c=mix(float3(accum.read(ip).rgb),c,1./(sample+1.));
 accum.write(half4(half3(c),1),ip);
}
uint hash(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16);}
kernel void resolve(texture2d<half,access::read> accum [[texture(0)]],texture2d<float,access::write> out [[texture(1)]],
 constant uint& frame [[buffer(0)]],uint2 p [[thread_position_in_grid]]){
 uint2 sz=uint2(out.get_width(),out.get_height());if(any(p>=sz))return;
 uint h=hash(p.x+sz.x*p.y+frame*13695689);
 float grain=(float(h&65535)+float(h>>16))*(1./65535.)-1.;
 float3 c=float3(accum.read(p).rgb);
 float3 blur=0;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)blur+=float3(accum.read(uint2(clamp(int2(p)+int2(i,j),0,int2(sz)-1))).rgb)/9.;
 c=mix(c,blur,.32)+.015*grain;
 out.write(float4(c,1),p);
}
