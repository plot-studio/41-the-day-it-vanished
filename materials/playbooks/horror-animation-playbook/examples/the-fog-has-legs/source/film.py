#!/usr/bin/env python3
"""Build, render, export, and validate The Fog Has Legs. Python standard library only."""
import argparse
import json
import os
import platform
import shutil
import struct
import subprocess as sp
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
B = Path("build")
D = Path("deliverables")
STEM = "The-Fog-Has-Legs"
FULL, WEB = (D / (STEM + suffix + ".mp4") for suffix in ("", "-Web"))
FPS = 30
LIMIT = 24 * 1024 * 1024
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y"]


def check(ok, reason):
    if not ok:
        raise SystemExit(reason)


def run(*args, save=None):
    print("•", *args[:4], "…", flush=True)
    start = time.monotonic()
    if save:
        with Path(save).open("wb") as f:
            sp.run(args, check=True, stdout=f)
    else:
        sp.run(args, check=True)
    print(f"  {time.monotonic()-start:.2f} s", flush=True)


def setup():
    check(platform.system() == "Darwin", "The renderer needs macOS with Metal.")
    for tool in ("clang++", "ffmpeg", "ffprobe", "cwebp"):
        check(shutil.which(tool), f"Missing {tool}. See GUIDE.md.")
    encoders = sp.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True)
    check("libx264 " in encoders and " aac " in encoders, "FFmpeg needs libx264 and AAC.")
    run("sh", "src/compile.sh")


def raw(path, width=1080, fps=30):
    return ["-f", "rawvideo", "-pixel_format", "rgba", "-video_size",
            f"{width}x{width*16//9}", "-framerate", str(fps), "-i", path]


def audio():
    return ["-f", "f32le", "-ar", "48000", "-ac", "2", "-i", B / "audio.f32"]


def sound(seconds):
    run(B / "sound", str(seconds), save=B / "audio.f32")
    check((B / "audio.f32").stat().st_size == seconds*48000*8, "Wrong audio length.")


def draft(seconds, quick=False):
    n = seconds*FPS
    count, stride = (10, n//10) if quick else (seconds*10, 3)
    run(B / "render", "432", str(n), "2", "0", str(count), str(stride), save=B / "draft.rgba")
    if quick:
        run(*FF, *raw(B/"draft.rgba",432), "-vf", "scale=252:448,tile=5x2",
            "-frames:v", "1", "-q:v","2", B/"tests.jpg")
    else:
        sound(seconds)
        run(*FF, *raw(B/"draft.rgba",432,10), *audio(), "-pix_fmt","yuv420p",
            "-c:v","libx264","-crf","14","-c:a","aac", B/"motion.mp4")


def render(seconds, samples):
    n = seconds*FPS
    path = B/"film.rgba"
    space = shutil.disk_usage(B).free + (path.stat().st_size if path.exists() else 0)
    check(space > n*1080*1920*4 + 600_000_000, "Insufficient space for intermediate frames.")
    run(B/"render", "1080", str(n), str(samples), "0", str(n), save=path)


def encode(seconds):
    check((B/"film.rgba").stat().st_size == seconds*FPS*1080*1920*4,
          "Raw frame count does not match duration. Render with the same --seconds.")
    sound(seconds)
    for path, quality in ((FULL,14), (WEB,16)):
        inputs = raw(B/"film.rgba") + audio()
        filters = "[0:v]scale=out_color_matrix=bt709,format=yuv420p[out]"
        rate = int(22.2*8*1024*1024/seconds/1000)-224
        for attempt in range(4):
            cap = ["-maxrate", f"{rate}k", "-bufsize", f"{rate}k"] if path==WEB else []
            source = FF + inputs + ["-filter_complex",filters,"-map","[out]","-map","1:a"]
            mux = ["-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
                   "-g","60","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",path]
            if path!=WEB and not os.getenv("SOFTWARE_ONLY"):
                try:
                    run(*source,"-c:v","h264_videotoolbox","-profile:v","high",
                        "-b:v","52M",*mux)
                    break
                except sp.CalledProcessError:
                    print("VideoToolbox unavailable. Retrying with x264.")
            run(*source,"-c:v","libx264","-preset","veryfast","-crf",str(quality+attempt*2),*cap,*mux)
            if path!=WEB or path.stat().st_size < LIMIT:
                break
            rate = int(rate*.85)
        else:
            raise SystemExit("Web version still exceeds the size limit.")


def posters(seconds):
    for title, t in (("thumbnail",11.6),("preview",1.8)):
        run(*FF,"-ss",str(t*seconds/20),"-i", FULL, "-frames:v","1",B/"still.png")
        run("cwebp","-quiet","-q","94","-m","6",B/"still.png","-o",D/(title+".webp"))
    indices = [round(t*seconds*FPS/20) for t in (.1,1.8,3.7,6.4,8.36,10.8,12.6,14.1,15.4,16.7,18.53,19.87)]
    select = "+".join(f"eq(n\\,{i})" for i in indices)
    run(*FF,"-i",FULL,"-vf",f"select={select},scale=360:640:flags=lanczos,tile=4x3:margin=8:padding=8:color=0x10161b",
        "-frames:v","1","-q:v","2",D/"contact-sheet.jpg")


def atoms(path):
    found=[]
    with path.open("rb") as f:
        while f.tell()<path.stat().st_size:
            pos=f.tell()
            length, box=struct.unpack(">I4s", f.read(8))
            if length==1:
                length=struct.unpack(">Q",f.read(8))[0]
            check(length>=8,"Invalid MP4 box.")
            found.append(box)
            f.seek(pos+length)
    return found


def verify(seconds):
    for path in (FULL,WEB):
        data=json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-of","json",path]))
        v,a=data["streams"]
        check((v["width"],v["height"],v["r_frame_rate"],v["codec_name"],v["pix_fmt"]) ==
              (1080,1920,"30/1","h264","yuv420p"),"Video format mismatch.")
        check(int(v["nb_frames"])==seconds*FPS and abs(float(v["duration"])-seconds)<.001,"Bad length.")
        check((a["codec_name"],a["sample_rate"],a["channels"])==("aac","48000",2),"Audio format mismatch.")
        check(abs(float(a["duration"])-seconds)<.03 and abs(float(a["start_time"]))<.025,"A/V mismatch.")
        boxes=atoms(path)
        check(boxes.index(b"moov")<boxes.index(b"mdat"),"Faststart missing.")
        check(path!=WEB or path.stat().st_size<LIMIT,"Web export too large.")
        run(*FF,"-xerror","-i",path,"-map","0:v","-map","0:a","-f","null","-")
        print(path, path.stat().st_size, "bytes, OK")
    for path in (D/"preview.webp",D/"thumbnail.webp",D/"contact-sheet.jpg"):
        run(*FF,"-xerror","-i",path,"-f","null","-")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task",nargs="?",default="all",
                     choices="all check preview render export verify".split())
    cli.add_argument("--seconds",type=int,choices=range(15,23),default=20)
    cli.add_argument("--samples",type=int,choices=(1,2,4,8),default=8)
    args=cli.parse_args()
    B.mkdir(exist_ok=True)
    D.mkdir(exist_ok=True)
    task=args.task
    if task != "verify":
        setup()
    if task=="check":
        draft(args.seconds,True)
        sound(args.seconds)
    if task=="preview":
        draft(args.seconds)
    if task in ("render","all"):
        render(args.seconds,args.samples)
    if task in ("export","all"):
        encode(args.seconds)
        posters(args.seconds)
    if task in ("verify","all","export"):
        verify(args.seconds)
