"""Карты ночных огней для планеты (равнопромежуточная проекция, 16 бит).
python ogni.py папка [ширина]
  ogni.png  — огни городов, пригородов и дорог (кадр «Настоящий мир», «Досье»)
  zhily.png — «жилы»: линии сети между городами и узлы-города (кадр «Рентген»)
Огни ставятся по координатам городов из goroda.py; суши на карте нет: ночью из космоса её почти не видно."""
import sys, os, math
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from goroda import spisok, SVET, MOSTY

out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 8192; H = W // 2
R = np.random.default_rng(7); C = spisok()
KM = 111.2


def px(lat, lon):
    return (lon + 180) / 360 * W, (90 - lat) / 180 * H


def tochki(lat, lon, sig_km, n):
    """n случайных огней вокруг точки, разброс sig_km."""
    la = lat + R.normal(0, sig_km / KM, n)
    lo = lon + R.normal(0, sig_km / (KM * max(.2, math.cos(math.radians(lat)))), n)
    return la, lo


def put(A, la, lo, w):
    x, y = px(la, lo); x = np.mod(x.astype(int), W); y = np.clip(y.astype(int), 0, H - 1)
    np.add.at(A, (y, x), w)


def dist(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[2], b[1], b[2]))
    return 6371 * math.acos(min(1, math.sin(la1) * math.sin(la2) + math.cos(la1) * math.cos(la2) * math.cos(lo1 - lo2)))


def gc(a, b, t):
    """Точка на дуге большого круга между городами a и b, t от 0 до 1."""
    def v(c): la, lo = math.radians(c[1]), math.radians(c[2]); return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    p, q = v(a), v(b); w = np.arccos(np.clip(p @ q, -1, 1))
    if w < 1e-9: return np.full_like(t, a[1]), np.full_like(t, a[2])
    s = (np.sin((1 - t)[:, None] * w) * p + np.sin(t[:, None] * w) * q) / np.sin(w)
    return np.degrees(np.arcsin(s[:, 2])), np.degrees(np.arctan2(s[:, 1], s[:, 0]))


# ---- рёбра сети: каждый город к 3–4 ближайшим соседям по суше
svyaz = {(a, b) for a, b in MOSTY} | {(b, a) for a, b in MOSTY}
rebra = set()
for i, a in enumerate(C):
    d = sorted((dist(a, b), j) for j, b in enumerate(C) if j != i and (b[4] == a[4] or (a[4], b[4]) in svyaz))
    lim = 700 if a[4] in ('us', 'ca', 'ru', 'br', 'sa', 'mx', 'zal', 'za') else 480
    for dd, j in d[:4 if a[4] in ('eu', 'us') else 3]:
        if dd < lim: rebra.add((min(i, j), max(i, j)))
print('gorodov', len(C), 'reber', len(rebra))

# ---- огни
A = np.zeros((H, W), np.float32)
for nm, lat, lon, pop, g in C:
    k = SVET.get(g, .6) * pop
    s = 5 + 8 * math.sqrt(pop)
    put(A, *tochki(lat, lon, s, int(k * 2600)), 1.)                  # центр
    put(A, *tochki(lat, lon, s * 2.4, int(k * 1500)), .5)             # пригороды
    for _ in range(int(6 + 6 * math.sqrt(pop))):                     # городки вокруг
        la, lo = tochki(lat, lon, s * 5, 1); put(A, *tochki(la[0], lo[0], 2.5 + 3 * R.random(), int(R.lognormal(3.6, .8))), .5)
for i, j in rebra:
    a, b = C[i], C[j]; L = dist(a, b); k = (SVET.get(a[4], .6) + SVET.get(b[4], .6)) / 2
    t = R.random(int(L / 3.)); la, lo = gc(a, b, t); n = len(t)
    la += R.normal(0, 7 / KM, n); lo += R.normal(0, 7 / KM, n); put(A, la, lo, .09 * k)   # дорога: тусклая полоса
    t0 = 0.
    while True:                                                      # городки вдоль и в стороне от дороги
        t0 += R.exponential(13 / max(L, 13))
        if t0 > 1: break
        la, lo = gc(a, b, np.array([t0])); off = R.normal(0, 45)
        put(A, *tochki(la[0] + off / KM * R.normal(), lo[0] + off / KM * R.normal(), 2 + 3 * R.random(), int(R.lognormal(3.3, 1.) * k)), .5)
A = gaussian_filter(A, .9, mode='wrap') + gaussian_filter(A, 4, mode='wrap') * .25
V = np.log1p(A / .6) / np.log1p(140 / .6)
Image.fromarray((np.clip(V, 0, 1) * 65535).astype(np.uint16)).save(os.path.join(out, 'ogni.png'))

# ---- жилы
Z = np.zeros((H, W), np.float32)
for i, j in rebra:
    a, b = C[i], C[j]; L = dist(a, b); t = np.linspace(0, 1, int(L / 1.2) + 2); la, lo = gc(a, b, t); put(Z, la, lo, 1.)
Z = np.minimum(gaussian_filter(Z, .8, mode='wrap') * 3, 1.)
U = np.zeros((H, W), np.float32)
for nm, lat, lon, pop, g in C:
    put(U, *tochki(lat, lon, 2 + 5 * math.sqrt(pop), int(300 * math.sqrt(pop))), 1.)
U = 1 - np.exp(-gaussian_filter(U, 1.3, mode='wrap') / 1.2)
Image.fromarray((np.clip(np.maximum(Z * .55, U), 0, 1) * 65535).astype(np.uint16)).save(os.path.join(out, 'zhily.png'))
print('gotovo', A.max(), float(V.mean()))
