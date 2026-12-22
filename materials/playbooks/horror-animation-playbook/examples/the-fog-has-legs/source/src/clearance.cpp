// A sampling diagnostic for the supplied layout. Update dimensions after moving the station.
#include "organism.hpp"
int main(){
    Mesh limb;
    bool anyHit=false;
    for(int j=0;j<6;++j){
        float wire=100, platform=100, shelter=100;
        for(int frame=0;frame<600;frame+=4){
            float t=(frame+.5f)/30;
            limb.v.clear();limb.idx.clear();
            walker(limb,t,j);
            for(auto &v:limb.v){
                V p=v.p;
                if(p.z < -10 || p.z>69 || p.y>8)continue;
                for(float x:{2.19f,5.81f,8.72f}){
                    float u=(p.z-12.9f)/23;u-=floorf(u);
                    float y=(x>8?7.31f:5.69f)-1.68f*u*(1-u);
                    wire=min(wire,hypotf(p.x-x,p.y-y));
                    if(x<8)wire=min(wire,hypotf(p.x-x,p.y-4.88f));
                }
                if(p.y<=1.22)platform=min(platform,max(p.x-12.47f,-6.1f-p.x));
                if(p.y<3&&p.y>0&&p.z>11.7&&p.z<20.3)
                    shelter=min(shelter,max(p.x-12.2f,9.3f-p.x));
            }
        }
        printf("Limb %d | nearest wire %.2f m | low clearance outside corridor %.2f m",
                j,wire,platform);
        if(shelter<100)printf(" | opposite shelter %.2f m",shelter);
        else printf(" | outside the shelter test region");
        puts("");
        anyHit |= wire<.10f||platform<0||shelter<0;
    }
    if(anyHit)fprintf(stderr,"Check poses near the rail corridor. This is a conservative sample, not a full collision simulation.\n");
    return anyHit?1:0;
}
