"""Decode both exports and check frame cadence, pixel format, audio and duration."""
import json, re, subprocess as sp
from pathlib import Path

def verify(version):
    movie = Path(f"output/final_{version}.mp4")
    info = json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", movie]))
    video,audio = info["streams"]
    assert (video["codec_name"],video["width"],video["height"],video["pix_fmt"]) == ("h264",1080,1920,"yuv420p")
    assert (video["r_frame_rate"],video["avg_frame_rate"],video["nb_frames"]) == ("30/1","30/1","720")
    assert video["color_space"] == "bt709"
    assert (audio["codec_name"],audio["sample_rate"],audio["channels"]) == ("aac","48000",2)
    assert all(abs(float(s["duration"])-24.)<.001 for s in (video,audio,info["format"]))
    # Decode video and audio, checking for corruption and missing or nonuniform presentation times.
    run = sp.run(["ffmpeg","-hide_banner","-nostats","-xerror","-i",movie,"-vf",
                  "scale=144:256,showinfo","-af","ebur128=peak=true","-f","null","-"],
                  stderr=sp.PIPE, text=True)
    if run.returncode:
        raise RuntimeError(run.stderr[-1200:])
    pts = list(map(float,re.findall(r'pts_time:\s*([0-9.]+)',run.stderr)))
    assert len(pts)==720 and all(abs(t-n/30)<.001 for n,t in enumerate(pts))
    summary = run.stderr.rsplit("Summary:",1)[-1]
    lufs = float(re.search(r'I:\s*([-0-9.]+) LUFS',summary).group(1))
    peak = float(re.search(r'Peak:\s*([-0-9.]+) dBFS',summary).group(1))
    assert -20<lufs<-11 and peak<0
    print(movie, movie.stat().st_size, "bytes, 720 frames, 24 s,",lufs,"LUFS,",peak,"dBTP",flush=True)

for name in ("clean","social"):
    verify(name)
