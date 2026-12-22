#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <CoreText/CoreText.h>
#import <CoreGraphics/CoreGraphics.h>
#include <fstream>
#include <chrono>
#include "station.hpp"
#include "camera.hpp"

using Clock=chrono::steady_clock;
void require(bool pass,NSString* reason){if(!pass){NSLog(@"%@",reason);exit(2);}}
void lettering(CGContextRef ctx,NSString* msg,float x,float y,float size,float width){
 CTFontRef font=CTFontCreateWithName(CFSTR("HelveticaNeue-Bold"),size,nullptr);
 NSDictionary *attr=@{(__bridge NSString*)kCTFontAttributeName:(__bridge id)font,
 (__bridge NSString*)kCTForegroundColorFromContextAttributeName:@YES};
 auto str=[[NSAttributedString alloc]initWithString:msg attributes:attr];
 CTLineRef line=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)str);
 auto b=CTLineGetBoundsWithOptions(line,kCTLineBoundsUseGlyphPathBounds);
 CGContextSaveGState(ctx);CGContextTranslateCTM(ctx,x,y);CGContextScaleCTM(ctx,width/b.size.width,1);
 CGContextSetTextPosition(ctx,-b.origin.x-b.size.width*.5,-b.origin.y-b.size.height*.5);
 CTLineDraw(line,ctx);CGContextRestoreGState(ctx);CFRelease(line);CFRelease(font);
}
vector<uint8_t> labels(){
 int w=1024,h=2048;vector<uint8_t> px(w*h*4);
 auto cs=CGColorSpaceCreateDeviceRGB();auto ctx=CGBitmapContextCreate(px.data(),w,h,8,w*4,cs,kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
   CGContextSetRGBFillColor(ctx,.058,.13,.19,1);
   CGContextFillRect(ctx,CGRectMake(0,0,w,h));
   CGContextSetRGBFillColor(ctx,1,.995,.953,1);
   lettering(ctx,@"2",512,1920,240,506);
   lettering(ctx,@"1",512,1664,240,332);
   lettering(ctx,@"Merewick",512,1408,161,854);
   CGContextSetRGBFillColor(ctx,0,0,0,1);CGContextFillRect(ctx,CGRectMake(0,1024,1024,256));
   CGContextSetRGBFillColor(ctx,1,1,1,1);lettering(ctx,@"M I N D   T H E   G A P",512,1152,160,946);
 CGContextRelease(ctx);CGColorSpaceRelease(cs);
 return px;
}
struct Batch{
 id<MTLBuffer> verts,indices;size_t n;
 void load(id<MTLDevice> dev,Mesh& m){
   auto buffer=[&](id<MTLBuffer> buf,const void* p,size_t len){
     if(!buf||buf.length<len)buf=[dev newBufferWithLength:len options:MTLResourceStorageModeShared];
     memcpy(buf.contents,p,len);return buf;
   };
   verts=buffer(verts,m.v.data(),m.v.size()*sizeof(Vertex));
   indices=buffer(indices,m.idx.data(),m.idx.size()*4);n=m.idx.size();
 }
 void draw(id<MTLRenderCommandEncoder> encoder){
   [encoder setVertexBuffer:verts offset:0 atIndex:1];
   [encoder drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:n indexType:MTLIndexTypeUInt32 indexBuffer:indices indexBufferOffset:0];
 }
};
int main(int argc,char**argv){@autoreleasepool{
 if(argc<6){fprintf(stderr,"Usage: render WIDTH FRAMES SAMPLES FIRST COUNT [stride]\n");return 2;}
 int W=atoi(argv[1]),H=W*16/9,total=atoi(argv[2]),samples=atoi(argv[3]),start=atoi(argv[4]),count=atoi(argv[5]),stride=argc>6?atoi(argv[6]):1;
 auto begin=Clock::now();
 id<MTLDevice> dev=MTLCreateSystemDefaultDevice();require(dev!=nil,@"No Metal device. Run on a Metal-enabled Mac in a local terminal.");
 fprintf(stderr,"%s | %dx%d | %d samples\n",dev.name.UTF8String,W,H,samples);
 id<MTLCommandQueue> queue=[dev newCommandQueue];
 NSError *err=nil;
 NSString *source=[NSString stringWithContentsOfFile:@"src/look.metal" encoding:NSUTF8StringEncoding error:&err];
 require(source!=nil,err.description);
 auto lib=[dev newLibraryWithSource:source options:nil error:&err];require(lib!=nil,err.description);
 MTLRenderPipelineDescriptor *desc=[MTLRenderPipelineDescriptor new];
 desc.vertexFunction=[lib newFunctionWithName:@"scene"];desc.fragmentFunction=[lib newFunctionWithName:@"shade"];
 desc.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;desc.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
 auto pipeline=[dev newRenderPipelineStateWithDescriptor:desc error:&err];require(pipeline!=nil,err.description);
 auto finish=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"finish"] error:&err];require(finish!=nil,err.description);
 auto resolve=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"resolve"] error:&err];require(resolve!=nil,err.description);
 MTLDepthStencilDescriptor* ds=[MTLDepthStencilDescriptor new];ds.depthCompareFunction=MTLCompareFunctionLess;ds.depthWriteEnabled=YES;auto depthState=[dev newDepthStencilStateWithDescriptor:ds];
 auto tex=[&](int w,int h,MTLPixelFormat fmt,MTLTextureUsage usage,bool shared=false){
    auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:NO];
    d.usage=usage;d.storageMode=shared?MTLStorageModeShared:MTLStorageModePrivate;
    return [dev newTextureWithDescriptor:d];
 };
 auto rt=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
 auto full=tex(W,H,MTLPixelFormatRGBA16Float,rt);
 auto mirror=tex(W/2,H/2,MTLPixelFormatRGBA16Float,rt);
 auto zbuf=tex(W,H,MTLPixelFormatDepth32Float,MTLTextureUsageRenderTarget);
 auto smallz=tex(W/2,H/2,MTLPixelFormatDepth32Float,MTLTextureUsageRenderTarget);
 auto accum=tex(W,H,MTLPixelFormatRGBA16Float,MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite);
 auto out=tex(W,H,MTLPixelFormatRGBA8Unorm,MTLTextureUsageShaderWrite,true);
 auto atlas=tex(1024,2048,MTLPixelFormatRGBA8Unorm,MTLTextureUsageShaderRead,true);
 [atlas replaceRegion:MTLRegionMake2D(0,0,1024,2048) mipmapLevel:0 withBytes:labels().data() bytesPerRow:4096];
 auto d3=[MTLTextureDescriptor new];d3.textureType=MTLTextureType3D;d3.width=d3.height=d3.depth=64;d3.pixelFormat=MTLPixelFormatR8Unorm;
 d3.storageMode=MTLStorageModeShared; d3.usage=MTLTextureUsageShaderRead;
 auto noise=[dev newTextureWithDescriptor:d3];vector<uint8_t> bytes(64*64*64);
 rng.seed(481);for(auto& v:bytes)v=rng()%256;
 [noise replaceRegion:MTLRegionMake3D(0,0,0,64,64,64) mipmapLevel:0 slice:0 withBytes:bytes.data() bytesPerRow:64 bytesPerImage:4096];
 Batch buildings={},animal={};
 {Mesh s;station(s);buildings.load(dev,s);fprintf(stderr,"Station: %zu triangles\n",buildings.n/3);}
 Mesh actor;vector<uint8_t> rgba(W*H*4);
 auto framesBegin=Clock::now();
 for(int num=0;num<count;num++){@autoreleasepool{
   unsigned frame=start+stride*num;
   for(unsigned j=0;j<samples;j++){@autoreleasepool{
     float phase=(j+.5f)/samples-.5f;
     float t=(frame+.5f+phase*.64f)*20.f/total;
     float jy=samples==1?0.f:(float((j*(samples==6?5:(samples>3?3:1))+samples/2)%samples)+.5f)/samples-.5f;
     Frame f=camera(t,W,H,phase,jy);
     actor.v.clear();actor.idx.clear();creature(actor,t);debris(actor,t,f);animal.load(dev,actor);
     if(num==0&&!j)fprintf(stderr,"Mantle and limbs: %zu triangles\n",animal.n/3);
     auto cmd=[queue commandBuffer];
     for(int pass=0;pass<2;pass++){
       Frame view=f;
       if(!pass){if(f.forward.y>0.80)continue;view.eye.y*=-1;view.right.y*=-1;view.up.y*=-1;view.forward.y*=-1;}
       auto r=[MTLRenderPassDescriptor renderPassDescriptor];
       auto color=r.colorAttachments[0];color.texture=pass?full:mirror;color.loadAction=MTLLoadActionClear;color.storeAction=MTLStoreActionStore;
       color.clearColor=MTLClearColorMake(.26,.34,.425,150);
       r.depthAttachment.texture=pass?zbuf:smallz;r.depthAttachment.loadAction=MTLLoadActionClear;r.depthAttachment.storeAction=MTLStoreActionDontCare;r.depthAttachment.clearDepth=1;
       auto enc=[cmd renderCommandEncoderWithDescriptor:r];[enc setRenderPipelineState:pipeline];[enc setDepthStencilState:depthState];
       [enc setVertexBytes:&view length:sizeof(Frame) atIndex:0];[enc setFragmentBytes:&view length:sizeof(Frame) atIndex:0];
       [enc setFragmentTexture:noise atIndex:0];[enc setFragmentTexture:atlas atIndex:1];[enc setFragmentTexture:pass?mirror:atlas atIndex:2];
       buildings.draw(enc);animal.draw(enc);[enc endEncoding];
     }
     auto compute=[&](id<MTLComputeCommandEncoder> ce){
       [ce dispatchThreadgroups:MTLSizeMake((W+15)/16,(H+15)/16,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];[ce endEncoding];
     };
     auto ce=[cmd computeCommandEncoder];[ce setComputePipelineState:finish];[ce setTexture:full atIndex:0];[ce setTexture:noise atIndex:1];[ce setTexture:accum atIndex:2];
     [ce setBytes:&f length:sizeof(Frame) atIndex:0];[ce setBytes:&j length:4 atIndex:1];compute(ce);
     if(j==samples-1){ce=[cmd computeCommandEncoder];[ce setComputePipelineState:resolve];[ce setTexture:accum atIndex:0];[ce setTexture:out atIndex:1];[ce setBytes:&frame length:4 atIndex:0];compute(ce);}
     [cmd commit];[cmd waitUntilCompleted];require(cmd.status==MTLCommandBufferStatusCompleted,cmd.error.description);
   }}
   [out getBytes:rgba.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
   if(fwrite(rgba.data(),1,rgba.size(),stdout)!=rgba.size())return 3;
   if(num%25==0||num==count-1)fprintf(stderr,"frame %d (%d/%d) %.3f s elapsed, %.4f s/frame\n",frame,num+1,count,chrono::duration<double>(Clock::now()-begin).count(),chrono::duration<double>(Clock::now()-framesBegin).count()/(num+1));
 }}
}return 0;}
