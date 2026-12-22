# Раскадровка: кадры с шагом 1/fps на отрезке, подпись времени; красная рамка — кадр сразу после найденной склейки.
import sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw

mp4, out, t0, t1, fps = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 12
cuts = json.load(open(sys.argv[7], encoding="utf-8"))["cuts"] if len(sys.argv) > 7 else []
w, h = 108, 192
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", mp4, "-vf", f"fps={fps},scale={w}:{h}",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
rows = (len(fr) + cols - 1) // cols
img = Image.new("RGB", (cols * w, rows * (h + 14)), (20, 20, 20))
dr = ImageDraw.Draw(img)
for i, f in enumerate(fr):
    x, y = (i % cols) * w, (i // cols) * (h + 14)
    img.paste(Image.fromarray(f), (x, y + 14))
    tt = t0 + i / fps
    cut = any(tt - 1 / fps < c <= tt for c in cuts)
    dr.text((x + 2, y + 1), f"{tt:.2f}", fill=(255, 80, 80) if cut else (230, 230, 230))
    if cut: dr.rectangle([x, y + 14, x + w - 1, y + 14 + h - 1], outline=(255, 0, 0), width=2)
img.save(out, quality=88)
print(out, img.size)
