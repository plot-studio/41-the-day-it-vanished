# Разбор картинки ролика: склейки, наплывы, движение камеры, цвет, подписи.
# Метод склеек и камеры — по замерам из finn-x-blender-mcp (F03): склейка = одиночный всплеск разницы,
# который не объясняется движением камеры; быстрый проезд камеры даёт плато, а не всплеск.
import sys, json, subprocess
import numpy as np
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
mp4, out = sys.argv[1], sys.argv[2]
FPS = float(sys.argv[3]) if len(sys.argv) > 3 else 24.0
W, H = 90, 160      # для камеры и склеек
CW, CH = 180, 320   # для цвета и подписей


def frames(w, h, fmt):
    ch = 3 if fmt == "rgb24" else 1
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"fps={FPS},scale={w}:{h}:flags=area",
                          "-f", "rawvideo", "-pix_fmt", fmt, "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8)
    return a.reshape(-1, h, w, ch).astype(np.float32) / 255


rgb = frames(CW, CH, "rgb24")
g = frames(W, H, "gray")[..., 0]
n = min(len(rgb), len(g)); rgb, g = rgb[:n], g[:n]
t = np.arange(n) / FPS

# --- разница кадров
d = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]

# --- движение камеры: масштаб перебором, сдвиг фазовой корреляцией
win = np.outer(np.hanning(H), np.hanning(W)).astype(np.float32)
scales = np.exp(np.linspace(-0.05, 0.05, 11))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cy, cx = (H - 1) / 2, (W - 1) / 2


def zoom_about_center(img, s):
    # s > 1: изображение увеличивается (наезд)
    return ndimage.map_coordinates(img, [cy + (yy - cy) / s, cx + (xx - cx) / s], order=1, mode="nearest")


def phase(a, b):
    A = np.fft.fft2((a - a.mean()) * win); B = np.fft.fft2((b - b.mean()) * win)
    R = A * np.conj(B); R /= np.abs(R) + 1e-9
    r = np.fft.ifft2(R).real
    k = np.unravel_index(np.argmax(r), r.shape)
    dy, dx = k[0], k[1]
    if dy > H // 2: dy -= H
    if dx > W // 2: dx -= W
    return r.max(), dx, dy


mot = np.zeros((n, 4), np.float32)  # tx(%W), ty(%W), logscale, residual
for k in range(1, n):
    best = None
    for s in scales:
        p = zoom_about_center(g[k - 1], s)
        pk, dx, dy = phase(g[k], p)
        if best is None or pk > best[0]: best = (pk, dx, dy, s, p)
    pk, dx, dy, s, p = best
    al = ndimage.shift(p, (dy, dx), order=1, mode="nearest")
    res = np.abs(g[k][8:-8, 8:-8] - al[8:-8, 8:-8]).mean()
    mot[k] = (dx / W * 100, dy / W * 100, np.log(s), res)

# --- склейки: всплеск разницы в 2+ раза выше соседей и остаток после выравнивания большой
cuts = []
for k in range(2, n - 2):
    nb = np.r_[d[max(1, k - 3):k], d[k + 1:k + 4]]
    Lk = g[k].mean(); Lp = g[k - 1].mean(); Lf = g[min(n - 1, k + 4)].mean()
    flash = (Lk - Lp > 0.06) and (abs(Lf - Lp) < 0.5 * (Lk - Lp))
    if d[k] > 0.08 and d[k] > 3.0 * np.median(nb) and mot[k, 3] > 0.035 and not flash:
        if not cuts or k - cuts[-1] > 3: cuts.append(k)

# --- наплывы: кадр = смесь кадров за 3 до и через 3 после
diss = []
for k in range(3, n - 3):
    a, b, c = g[k - 3], g[k + 3], g[k]
    ends = np.abs(a - b).mean()
    if ends < 0.06: continue
    v = (a - b).ravel(); w = (c - b).ravel()
    al = float(v @ w / (v @ v + 1e-9))
    if not 0.2 < al < 0.8: continue
    resid = np.abs(c - (al * a + (1 - al) * b)).mean()
    if resid < 0.5 * min(np.abs(c - a).mean(), np.abs(c - b).mean()):
        if not any(abs(k - x) <= 3 for x in cuts) and (not diss or k - diss[-1] > 6): diss.append(k)

edits = sorted(cuts + diss)

# --- смены картинки (новый предмет в кадре): кадр сильно отличается от кадра 0,5 с назад
sm = np.stack([ndimage.zoom(ndimage.uniform_filter(x, 5), 0.2, order=1) for x in g])
lag = int(round(FPS / 2))
nov = np.zeros(n, np.float32)
nov[lag:] = np.abs(sm[lag:] - sm[:-lag]).mean((1, 2))
NOV_T = float(sys.argv[4]) if len(sys.argv) > 4 else 0.09
beats = []
for k in range(lag, n):
    if nov[k] > NOV_T and nov[k] == nov[max(lag, k - lag):k + lag + 1].max():
        if not beats or k - beats[-1] >= lag: beats.append(k)

# --- скорость камеры в % ширины кадра в секунду (вне склеек и наплывов)
near_edit = np.zeros(n, bool)
for e in edits: near_edit[max(0, e - 2):e + 3] = True
near_edit[0] = True
speed = (np.hypot(mot[:, 0], mot[:, 1]) + np.abs(mot[:, 2]) * (H / 2) / W * 100) * FPS
speed_s = ndimage.median_filter(speed, 5)
ok = ~near_edit
mv = speed_s[ok]
moving = float((mv > 10).mean()) if len(mv) else 0
drift = float((mv > 2).mean()) if len(mv) else 0
fast = float((mv > 60).mean()) if len(mv) else 0

# классы движений: отрезки >= 0.2 с со скоростью > 10 %/с, по главной составляющей
moves = []
k = 1
while k < n:
    if ok[k] and speed_s[k] > 10:
        j = k
        while j < n and ok[j] and speed_s[j] > 10: j += 1
        if (j - k) / FPS >= 0.2:
            zx = mot[k:j, 2].sum() * (H / 2) / W * 100; tx = mot[k:j, 0].sum(); ty = mot[k:j, 1].sum()
            dom = max([("push_in", zx), ("pull_back", -zx), ("pan", abs(tx)), ("tilt", abs(ty))], key=lambda z: z[1])[0]
            moves.append(dict(t=round(k / FPS, 2), dur=round((j - k) / FPS, 2), kind=dom, peak=round(float(speed_s[k:j].max()), 1)))
        k = j
    else:
        k += 1

# --- цвет по кадрам
mx = rgb.max(-1); mn = rgb.min(-1)
sat = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0)
luma = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
bright = luma.mean((1, 2)); satm = sat.mean((1, 2)); contr = luma.std((1, 2)); dark = (luma < 0.15).mean((1, 2))
warm = (rgb[..., 0] - rgb[..., 2]).mean((1, 2))

# --- подписи: жёлтые/белые жирные буквы с тёмной обводкой в средней-нижней полосе
hsv_h = np.zeros_like(mx)
r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
yellow = (r_ > 0.75) & (g_ > 0.6) & (b_ < 0.45) & (sat > 0.45)
white = (luma > 0.9) & (sat < 0.15)
rows_y = yellow.mean(2)  # доля жёлтого по строкам
cap = []
for k in range(n):
    band = rows_y[k, int(CH * 0.45):int(CH * 0.9)]
    if band.max() > 0.12:
        ys = np.where(band > 0.06)[0] + int(CH * 0.45)
        cap.append((k, float(ys.mean() / CH), float((ys.max() - ys.min() + 1) / CH)))
cap_frac = len(cap) / n
cap_y = float(np.median([c[1] for c in cap])) if cap else None
cap_h = float(np.median([c[2] for c in cap])) if cap else None

# --- куски между монтажными точками
bounds = [0] + edits + [n]
shots = []
for a, b in zip(bounds[:-1], bounds[1:]):
    if b - a < 2: continue
    shots.append(dict(t=round(a / FPS, 2), dur=round((b - a) / FPS, 2),
                      bright=round(float(bright[a:b].mean()), 3), sat=round(float(satm[a:b].mean()), 3),
                      contrast=round(float(contr[a:b].mean()), 3), dark=round(float(dark[a:b].mean()), 3),
                      move=round(float(np.median(speed_s[a:b])), 1)))

res = dict(file=mp4, fps=FPS, frames=n, dur=round(n / FPS, 2), beats=[round(b / FPS, 2) for b in beats], n_beats=len(beats), beat_every=round(n / FPS / max(1, len(beats)), 2), nov=[round(float(x), 3) for x in nov],
           cuts=[round(c / FPS, 2) for c in cuts], dissolves=[round(c / FPS, 2) for c in diss],
           n_cuts=len(cuts), n_diss=len(diss), n_shots=len(shots),
           asl=round(n / FPS / max(1, len(shots)), 2),
           moving=round(moving, 3), drift=round(drift, 3), fast=round(fast, 3),
           n_moves=len(moves), moves=moves,
           move_kinds={k: sum(1 for m in moves if m["kind"] == k) for k in ["push_in", "pull_back", "pan", "tilt"]},
           bright=round(float(bright.mean()), 3), sat=round(float(satm.mean()), 3), contrast=round(float(contr.mean()), 3),
           dark=round(float(dark.mean()), 3), warm=round(float(warm.mean()), 3),
           cap_frac=round(cap_frac, 3), cap_y=cap_y and round(cap_y, 3), cap_h=cap_h and round(cap_h, 3),
           shots=shots, speed=[round(float(x), 1) for x in speed_s], d=[round(float(x), 4) for x in d])
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(json.dumps({k: res[k] for k in ["dur", "n_beats", "beat_every", "n_cuts", "n_diss", "n_shots", "asl", "moving", "drift", "fast", "n_moves", "move_kinds", "bright", "sat", "dark", "cap_frac", "cap_y", "cap_h"]}, ensure_ascii=False))
