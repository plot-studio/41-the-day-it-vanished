"""Mux a high quality master, make a smaller social encode, then derive stills from the actual film."""
import json
from pathlib import Path
import subprocess as sp
import time

def ff(*args):
    sp.run(["ffmpeg", "-v", "error", "-xerror", "-y", *args], check=True)

def finish():
    start = time.perf_counter()
    assert Path("work/score.f32").stat().st_size == 48000*24*2*4
    for version in ("clean", "social"):
        master = version == "clean"
        codec = ["-c:v", "copy"] if master else [
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high",
            "-level:v", "4.1", "-g", "60", "-maxrate", "18M", "-bufsize", "32M",
            "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
        ff("-i", "work/picture.mp4", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "work/score.f32",
           "-map", "0:v:0", "-map", "1:a:0", *codec, "-c:a", "aac", "-b:a", "320k" if master else "256k",
           "-af", "volume=-2.6dB" if master else "volume=-1.35dB",
           "-metadata", "title=Falling Into a Black Hole", "-movflags", "+faststart",
           f"output/final_{version}.mp4")
        print(version, round(time.perf_counter()-start, 3), flush=True)
    encoded = time.perf_counter()
    for name, width, frames in [
        ("preview",1080,[84]),
        ("contact_sheet",360,[0,84,177,230,288,343,406,475,541,588,651,683])]:
        select = "+".join(f"eq(n,{f})" for f in frames)
        filters = (f"select='{select}',scale={width}:-1:flags=lanczos:in_color_matrix=bt709:"
                   "out_color_matrix=bt601:out_range=pc,format=yuvj444p,setsar=1")
        if len(frames)>1:
            filters += ",tile=4x3:padding=6:margin=6:color=0x06080d"
        ff("-i", "output/final_clean.mp4", "-vf", filters, "-frames:v", "1", "-q:v", "1", f"output/{name}.jpg")
    timing = dict(exports=round(encoded-start,3),stills=round(time.perf_counter()-encoded,3))
    Path("work/finish.json").write_text(json.dumps(timing))
    print(timing)

if __name__ == "__main__":
    finish()
