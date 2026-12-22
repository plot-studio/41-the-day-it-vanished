// Falling into a Black Hole | Offscreen Metal host.  stdout is RGBA8, frame numbers at 30 Hz.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <cstdio>
#include <vector>
#include <chrono>
#include <cmath>
using namespace std;
using Device=id<MTLDevice>;
using Tex=id<MTLTexture>;
using Cmd=id<MTLCommandBuffer>;
using PS=id<MTLComputePipelineState>;
using Writer=id<MTLComputeCommandEncoder>;
Device gpu;
id<MTLLibrary> lib;
id<MTLCommandQueue> queue;
double now(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();}
PS program(NSString *name){
    NSError *err=nil;auto f=[lib newFunctionWithName:name];
    auto p=[gpu newComputePipelineStateWithFunction:f error:&err];
    if(!p){NSLog(@"%@ %@",name,err);exit(1);}return p;
}
Tex texture(int w,int h,MTLPixelFormat kind=MTLPixelFormatRGBA16Float,bool mips=false){
    auto spec=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:kind width:w height:h mipmapped:mips];
    spec.storageMode=MTLStorageModePrivate;spec.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
    auto t=[gpu newTextureWithDescriptor:spec];if(!t)exit(2);return t;
}
struct Uniform {float width,height,time,index,count,frame,rx,ry;};
void compute(Cmd cb,PS p,int w,int h,const Uniform& u,NSArray<id<MTLTexture>> *textures,id<MTLBuffer> dest=nil){
    Writer c=[cb computeCommandEncoder];[c setComputePipelineState:p];
    [c setBytes:&u length:sizeof(u) atIndex:0];int j=0;
    for(Tex tex in textures)[c setTexture:tex atIndex:j++];
    if(dest)[c setBuffer:dest offset:0 atIndex:1];
    int bx=h==1?64:16,by=h==1?1:8;
    [c dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(bx,by,1)];[c endEncoding];
}
void finish(Cmd cb){[cb waitUntilCompleted]; if(cb.error){NSLog(@"%@",cb.error);exit(3);}}
float radical(int x,int base){
    float a=0,m=1.f/base;while(x){a+=(x%base)*m;m/=base;x/=base;}return a;
}
int main(int argc,const char** argv){@autoreleasepool{
    double start=now();
    if(argc<4){fprintf(stderr,"usage: work/orbit WIDTH SAMPLES FRAME ... or START:STOP:STEP\n");return 1;}
    int w=atoi(argv[1]),h=w*16/9,s=atoi(argv[2]);vector<int> frames;
    for(int i=3;i<argc;i++){
        int a=0,b=0,k=1;
        if(sscanf(argv[i],"%d:%d:%d",&a,&b,&k)>1){for(int f=a;f<b;f+=k)frames.push_back(f);}
        else frames.push_back(a);
    }
    gpu=MTLCreateSystemDefaultDevice();
    if(!gpu){fprintf(stderr,"Metal unavailable. Run from a Terminal session with GPU access.\n");return 2;}
    queue=[gpu newCommandQueue];NSError* err=nil;
    NSString *src=[NSString stringWithContentsOfFile:@"src/light.metal" encoding:NSUTF8StringEncoding error:&err];
    if(!src){NSLog(@"%@",err);return 2;}
    lib=[gpu newLibraryWithSource:src options:nil error:&err];if(!lib){NSLog(@"%@",err);return 3;}
    auto backdrop=program(@"backdrop"),plasma=program(@"plasma"),integrate=program(@"integrate"),
         scene=program(@"scene"),reduce=program(@"reduceBloom"),spread=program(@"spreadBloom"),grade=program(@"grade");
    auto sky=texture(8192,4096,MTLPixelFormatRGBA16Float,true),disk=texture(4096,4096,MTLPixelFormatRGBA16Float,true);
    auto paths=texture(8192,385,MTLPixelFormatR32Float),escape=texture(8192,1,MTLPixelFormatRG32Float);
    auto film=texture(w,h);
    Uniform u={(float)w,(float)h,0,0,(float)s,0,0,0};
    Cmd prep=[queue commandBuffer];
    compute(prep,backdrop,8192,4096,u,@[sky]);compute(prep,plasma,4096,4096,u,@[disk]);
    auto blit=[prep blitCommandEncoder];[blit generateMipmapsForTexture:sky];[blit generateMipmapsForTexture:disk];[blit endEncoding];[prep commit];
    const int levels=8;Tex down[levels+1],up[levels+1]; down[0]=film;
    for(int l=1;l<=levels;l++){
        down[l]=texture(max(1,w>>l),max(1,h>>l));
        up[l]=texture(max(1,w>>l),max(1,h>>l));
    }
    up[levels]=down[levels];
    id<MTLBuffer> buffers[3];Cmd running[3]={nil,nil,nil};
    for(auto &buffer:buffers)buffer=[gpu newBufferWithLength:w*h*4 options:MTLResourceStorageModeShared];
    finish(prep);
    fprintf(stderr,"%.2fs setup | %s | %dx%d | %d spp | %zu frames\n",now()-start,gpu.name.UTF8String,w,h,s,frames.size());
    for(int i=0;i<frames.size()+3;i++){@autoreleasepool{
        int slot=i%3;
        if(i>=3){
            finish(running[slot]);
            if(fwrite(buffers[slot].contents,4,w*h,stdout)!=w*h)return 4;
            if(i==3||((i-2)%30)==0) fprintf(stderr,"frame %d | %d/%zu | %.2fs\n",frames[i-3],i-2,frames.size(),now()-start);
        }
        if(i>=frames.size()) continue;
        int frame=frames[i];Cmd cb=[queue commandBuffer];running[slot]=cb;
        u.frame=frame;
        for(int j=0;j<s;j++){
            u.index=j;u.time=(frame+0.32f*((j+0.5f)/s-0.5f))/30.f;
            u.rx=s==1?0:radical(j+1,2)-.5f;u.ry=s==1?0:radical(j+1,3)-.5f;
            compute(cb,integrate,8192,1,u,@[paths,escape]);
            compute(cb,scene,w,h,u,@[sky,disk,paths,escape,film]);
        }
        u.time=frame/30.f;
        for(int l=1;l<=levels;l++){
            u.index=l;compute(cb,reduce,down[l].width,down[l].height,u,@[down[l-1],down[l]]);
        }
        for(int l=levels-1;l>=1;l--){
            u.index=l;compute(cb,spread,down[l].width,down[l].height,u,@[down[l],up[l+1],up[l]]);
        }
        compute(cb,grade,w,h,u,@[film,up[1],down[3],down[5]],buffers[slot]);[cb commit];
    }}
    fflush(stdout);fprintf(stderr,"completed in %.3fs\n",now()-start);
    return 0;
}}
