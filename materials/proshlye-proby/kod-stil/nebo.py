"""Млечный Путь, посчитанный шумом: звёзды, пылевые рукава, тёплый центр. python nebo.py выход.png [ширина] [высота] [наклон°] [зерно]"""
import sys, numpy as np
from scipy.ndimage import zoom, gaussian_filter
from PIL import Image
out = sys.argv[1]; W, H = int(sys.argv[2]), int(sys.argv[3]); ang = float(sys.argv[4]) if len(sys.argv) > 4 else 58; R = np.random.default_rng(int(sys.argv[5]) if len(sys.argv) > 5 else 5)
def fbm(w, h, base, octs=7, gain=.55, ridge=False):
    z = np.zeros((h, w), np.float32); a = 1.; s = 0
    for o in range(octs):
        n = base * 2 ** o; gh, gw = int(n * h / w) + 4, n + 4
        if gw > w: break
        g = zoom(R.random((gh, gw)).astype(np.float32), (h / (gh - 3), w / (gw - 3)), order=3)[:h, :w]
        if g.shape != (h, w): g = np.pad(g, ((0, h - g.shape[0]), (0, w - g.shape[1])), 'edge')
        if ridge: g = 1 - np.abs(2 * g - 1)
        z += g * a; s += a; a *= gain
    return z / s
y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = (x - W / 2) / H; y = (y - H / 2) / H; t = np.deg2rad(ang)
u = x * np.cos(t) - y * np.sin(t); v = x * np.sin(t) + y * np.cos(t)          # вдоль и поперёк полосы
n1, n2, d1 = fbm(W, H, 5), fbm(W, H, 11), fbm(W, H, 6, ridge=True, gain=.62)
v2 = v + (n1 - .5) * .22
band = np.exp(-(v2 / .17) ** 2) * .75 + np.exp(-(v2 / .36) ** 2) * .3; core = np.exp(-((u + .12) / .42) ** 2) * np.exp(-(v2 / .13) ** 2)
d2 = fbm(W, H, 14, ridge=True, gain=.66); lane = np.exp(-((v2 - .02 + (n2 - .5) * .12) / .045) ** 2)
dust = np.clip(np.clip((d2 - .52) * 4.2, 0, 1) * np.exp(-(v2 / .15) ** 2) * .8 + lane * np.clip((n1 - .3) * 3, 0, 1) * .85, 0, 1)
neb = band * (.35 + 1.1 * n2 ** 1.6) + core * 1.15 * (.5 + n1); neb *= 1 - .9 * dust
warm, cold = np.array([1., .80, .64]), np.array([.46, .62, 1.]); k = np.clip(core * 1.5 + .25, 0, 1)[..., None]
im = neb[..., None] * (warm * k + cold * (1 - k)) * .085 + np.array([.0022, .0042, .0105]) * (1.2 + 1.2 * y[..., None])
pink = np.clip(fbm(W, H, 16) - .64, 0, 1) * 9 * band * (1 - dust); im += pink[..., None] * np.array([.5, .12, .2]) * .035
N = int(W * H / 60); p = band * .8 + .16; p = p * (1 - .75 * dust)                     # звёзды гуще в полосе
X, Y = R.integers(0, W, N * 4), R.integers(0, H, N * 4); ok = R.random(N * 4) < p[Y, X] * .6; X, Y = X[ok], Y[ok]
b = np.clip(R.pareto(1.7, len(X)) * .028, 0, 4); tc = R.random((len(X), 1)); c = (1 - tc) * np.array([.7, .82, 1.]) + tc * np.array([1., .86, .68])
st = np.zeros((H, W, 3), np.float32); np.add.at(st, (Y, X), b[:, None] * c); s = W / 3840
big = st * (st.max(-1, keepdims=True) > 1.6)
im = im + gaussian_filter(st, (.75 * s + .25, .75 * s + .25, 0)) * 3.4 + gaussian_filter(big, (3.2 * s, 3.2 * s, 0)) * 5 + gaussian_filter(big, (11 * s, 11 * s, 0)) * 7
im = 1 - np.exp(-im * 2.1); Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(out); print(out)
