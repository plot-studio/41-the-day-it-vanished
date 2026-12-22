"""Inspect finished encodes and save a frame-by-frame timeline under build/review."""
import argparse
from array import array
from math import log10, sqrt
import subprocess as sp
from film import B, FULL, WEB, FF, FPS, check


def decode(path, *args):
    return sp.check_output([*FF, "-xerror", "-i", path, *args, "-"])


def measure_sound(seconds):
    def db(buf):
        rms = sqrt(sum(v*v for v in buf)/len(buf))
        return 20*log10(max(1e-6,rms/32768))
    for path in (FULL, WEB):
        samples = array("h",decode(path,"-vn","-ac","1","-ar","48000","-f","s16le"))
        check(abs(len(samples)-48000*seconds)<1024, "Unexpected length after AAC decode.")
        print(path.name, len(samples), "mono samples")
        for a,b in [(8.31,8.75),(13.10,13.54),(15.1,15.6),(17.1,17.55),(18.89,19.33)]:
            part = samples[round(a*seconds*2400):round(b*seconds*2400)]
            print(f"  {a:5.2f} to {b:5.2f} on the story clock | RMS {db(part):5.1f} dBFS")


def measure_picture(seconds):
    out = B / "review"
    out.mkdir(exist_ok=True,parents=True)
    picture = decode(FULL,"-vf","scale=90:160:flags=area,format=gray","-an","-f","rawvideo")
    pixels = 90*160
    check(len(picture)==seconds*FPS*pixels, "Unexpected picture count.")
    changes = []
    for j in range(1,seconds*FPS):
        k = pixels*j
        a,b = picture[k-pixels:k],picture[k:k+pixels]
        changes.append((round(sum(abs(x-y) for x,y in zip(a,b))/pixels,2),j))
    print("Smallest frame difference and frame number", min(changes))
    print("Largest changes and frame numbers", sorted(changes,reverse=True)[:6])
    sp.run([*FF,"-i",FULL,"-vf","scale=90:160:flags=area,tile=15x10:padding=1",
            "-fps_mode","vfr","-q:v","2",out/"timeline-%02d.jpg"],check=True)
    print("Review the timeline sheets and listen to the full mix. These measurements are diagnostic.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=20, choices=range(15,23))
    runtime=parser.parse_args().seconds
    measure_sound(runtime)
    measure_picture(runtime)
