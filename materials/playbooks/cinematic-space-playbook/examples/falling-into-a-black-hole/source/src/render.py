"""Local Metal render driver. Run from the project root."""
import json, subprocess as sp, sys, time
from pathlib import Path

def run(name, width, samples, frames):
    if width <= 0 or width % 18 or samples < 1:
        raise ValueError('Choose a positive multiple of 18 for width and at least one sample.')
    height=width*16//9
    log=Path('work')/(name+'.log')
    start=time.perf_counter()
    if name=='master':
        dst=['-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset','medium','-crf','13','-threads','5','-g','60','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','work/picture.mp4']
    elif name.startswith("move"):
        dst=['-c:v','libx264','-crf','14','-pix_fmt','yuv420p','work/'+name+'.mp4']
    else:
        dst=['-q:v','1','-pix_fmt','yuvj444p','work/'+name+'-%02d.jpg']
    with log.open('w') as fh:
        r=sp.Popen(['work/orbit',str(width),str(samples),*frames],stdout=sp.PIPE,stderr=fh)
        ret=sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size',f'{width}x{height}','-framerate','30','-i','pipe:0',*dst],stdin=r.stdout)
        r.stdout.close()
        if r.wait() or ret.returncode:
            print(log.read_text());raise SystemExit(1)
    seconds=round(time.perf_counter()-start,3)
    print(log.read_text(),flush=True)
    with open('work/times.jsonl','a') as fh:
        fh.write(json.dumps(dict(name=name,width=width,samples=samples,frames=frames,seconds=seconds))+'\n')

if __name__ == '__main__':
    if len(sys.argv) < 5:
        raise SystemExit('Usage: python3 src/render.py NAME WIDTH SAMPLES FRAME [FRAME ...]')
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:])
