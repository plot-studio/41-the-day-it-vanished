"""Плёнка канала: одна на все кадры всех роликов, для любого рендерера. Числа — в vid.json, раздел plyonka.

    python src/kino/plyonka.py DO.png GOTOVYJ.png                       один кадр: первый — для proverka_kadra.py, второй — для критика
    python src/kino/plyonka.py do.mp4 gotovyj.mp4                       сшитая лента, звук остаётся
    python src/kino/plyonka.py "kadry/%04d.png" gotovyj.mp4 --fps 30    кадры по номерам: png или tif, лучше 16 бит

Порядок как в камере: кайма по краям → ореол вокруг яркого → пыль на стекле → тёмные углы → уровень чёрного → зерно.
Кадр подаётся после тональной кривой AgX, таким, каким он виден на экране; линейный EXR не подойдёт.
Клади один раз, после сшивки всех сцен. Подписи и счётчик — поверх плёнки: на них зерна нет.
Кадр 1080×1920 считается около двух секунд на одном ядре, лента — на половине ядер сразу. Нужны numpy, Pillow, ffmpeg.
"""
import argparse, json, os, subprocess, sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image

for p in (sys.stdout, sys.stderr): p.reconfigure(encoding='utf-8')
V = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vid.json'), encoding='utf-8'))['plyonka']
SVET = np.array([.2126, .7152, .0722], np.float32)


def razmyt(a, r):
    """Мягкое размытие на уменьшенной копии: a — высота × ширина × цвет, r — радиус в точках этой копии."""
    H, W = a.shape[:2]; n = int(r * 3) + 1; b = np.pad(a, ((n, n), (n, n), (0, 0)), mode='edge'); fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]
    G = np.exp(-2 * (np.pi * r) ** 2 * (fy ** 2 + fx ** 2))[..., None]; return np.fft.irfft2(np.fft.rfft2(b, axes=(0, 1)) * G, s=b.shape[:2], axes=(0, 1))[n:n + H, n:n + W].astype(np.float32)


def umenshit(a, k): h, w = a.shape[0] // k, a.shape[1] // k; return a[:h * k, :w * k].reshape(h, k, w, k, -1).mean((1, 3))
def uvelichit(a, H, W): return np.stack([np.asarray(Image.fromarray(a[..., i]).resize((W, H), Image.BILINEAR)) for i in range(a.shape[2])], -1)


def rastyanut(c, s):
    """Один цветовой слой, увеличенный в s раз вокруг середины: так у края появляется кайма."""
    H, W = c.shape; y, x = (np.clip(n / 2 - .5 + (np.arange(n) - n / 2 + .5) / s, 0, n - 1.001) for n in (H, W)); i, j = y.astype(int), x.astype(int); u, v = (y - i)[:, None].astype(np.float32), (x - j).astype(np.float32)
    b = c[:, j] * (1 - v) + c[:, j + 1] * v; return b[i] * (1 - u) + b[i + 1] * u


class Plyonka:
    """Стекло и углы считаются один раз: рисунок пыли один и тот же на всех кадрах канала."""
    def __init__(s, H, W):
        s.H, s.W, s.m = H, W, max(H, W) / 1920; g = np.random.default_rng(41); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2)) / 2 ** .5
        s.ugly = (1 - V['ugly_temnee_centra'] * r ** 2.4)[..., None]; st = np.zeros((H, W), np.float32)
        for _ in range(V['steklo']['pylinok']):                                                          # пылинка на стекле не в фокусе: мягкий кружок с чуть светлым краем
            R = float(g.uniform(3, 15)) * s.m; cy, cx = g.uniform(0, H), g.uniform(0, W); a, b, c, d = (int(max(0, v)) for v in (cy - R * 2, cy + R * 2 + 2, cx - R * 2, cx + R * 2 + 2)); q = np.hypot(y[a:b, c:d] - cy, x[a:b, c:d] - cx) / R
            st[a:b, c:d] += g.uniform(.25, 1) * np.clip((1.15 - q) * 4, 0, 1) * (.55 + .45 * np.clip(q, 0, 1) ** 3)
        pyatna = razmyt(g.standard_normal((H // 16 + 1, W // 16 + 1, 1)).astype(np.float32), 4 * s.m); pyatna = np.clip(pyatna / pyatna.std() - .6, 0, 2); s.steklo = (st[..., None] + .35 * uvelichit(pyatna, H, W)) * V['steklo']['sila']

    def kadr(s, a, nomer=0):
        """a — кадр 0…1 так, как он виден на экране. nomer — номер кадра: у каждого своё зерно."""
        H, W = s.H, s.W; k = V['kajma_px'] * s.m / (max(H, W) / 2); a = np.stack([rastyanut(a[..., 0], 1 + k), a[..., 1], rastyanut(a[..., 2], 1 - k)], -1); L = a ** 2.2
        m = umenshit(L, 4); O = V['oreol']; yark = np.clip(m - O['porog'], 0, None) * np.array(O['cvet'], np.float32); ore = np.clip(razmyt(yark, O['radius_px'] * s.m / 4) + .35 * razmyt(yark, O['radius_px'] * s.m) - 1.35 * yark, 0, None)      # только вокруг яркого: само яркое не желтеет
        shir = razmyt(umenshit(m, 4), 8 * s.m); L = L + O['sila'] * uvelichit(ore, H, W) + s.steklo * uvelichit(np.clip(shir - .12, 0, None), H, W); L = L * s.ugly
        a = np.clip(L, 0, None) ** (1 / 2.2); a = np.where(a > .9, .9 + .1 * np.tanh((a - .9) / .1), a); ch = np.array(V['chyornoe'], np.float32); a = ch + (1 - ch) * a                        # светлое уходит в белое плавно, чёрное чуть приподнято
        g = np.random.default_rng([41, nomer]); z = g.standard_normal((H, W, 1), np.float32) * .85 + g.standard_normal((H, W, 3), np.float32) * .35; t = V['zerno_px'] * s.m / 2.6
        for o in (0, 1): z = z + t * (np.roll(z, 1, o) + np.roll(z, -1, o))
        Y = np.clip(a @ SVET, 0, 1)[..., None]; return np.clip(a + z / z.std() * V['zerno_sila'] * (.3 + .7 * 4 * Y * (1 - Y)), 0, 1)


def _start(H, W): global P1; P1 = Plyonka(H, W)
def _kadr(n, b): return (P1.kadr(np.frombuffer(b, '<u2').reshape(P1.H, P1.W, 3).astype(np.float32) / 65535, n) * 65535).astype('<u2').tobytes()


def lenta(otkuda, kuda, fps, crf, yader):
    vhod = (['-framerate', str(fps)] if '%' in otkuda else []) + ['-i', otkuda]; p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,color_space', '-of', 'json', *(vhod if '%' in otkuda else [otkuda])], capture_output=True, text=True)
    if p.returncode or not p.stdout.strip(): sys.exit('не открылось: ' + otkuda + ' ' + p.stderr.strip())
    d = json.loads(p.stdout)['streams'][0]; W, H, r = d['width'], d['height'], str(fps) if '%' in otkuda else d['r_frame_rate']; bez_metki = '%' not in otkuda and d.get('color_space', 'unknown') == 'unknown'; n = 0; dlya = W * H * 6; ochered = deque()      # цвет в файле не подписан: считаем bt709, как у всех роликов
    A = subprocess.Popen(['ffmpeg', '-v', 'error', *vhod, *(['-vf', 'scale=in_color_matrix=bt709'] if bez_metki else []), '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-'], stdout=subprocess.PIPE)
    B = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', r, '-i', '-', *([] if '%' in otkuda else ['-i', otkuda, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy']), '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'medium', '-tune', 'grain', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', kuda], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(yader, initializer=_start, initargs=(H, W)) as E:                            # кадры считаются вразброс, пишутся по порядку
        while len(b := A.stdout.read(dlya)) == dlya:
            ochered.append(E.submit(_kadr, n, b)); n += 1
            if len(ochered) > yader * 2: B.stdin.write(ochered.popleft().result())
        while ochered: B.stdin.write(ochered.popleft().result())
    B.stdin.close(); A.wait(); B.wait(); print(f'кадров {n}, {W}×{H} → {kuda}'); return n and not B.returncode


if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('otkuda'); q.add_argument('kuda'); q.add_argument('--fps', type=float, default=30); q.add_argument('--crf', type=int, default=12, help='сжатие ленты: меньше — чище'); q.add_argument('--nomer', type=int, default=0, help='номер одиночного кадра'); q.add_argument('--yader', type=int, default=max(1, (os.cpu_count() or 2) // 2), help='сколько ядер занять'); A = q.parse_args()
    if A.kuda.lower().endswith(('.png', '.jpg', '.tif')):
        a = np.asarray(Image.open(A.otkuda).convert('RGB'), np.float32) / 255; Image.fromarray((Plyonka(*a.shape[:2]).kadr(a, A.nomer) * 255 + .5).astype(np.uint8)).save(A.kuda); print('готово:', A.kuda)
    else: sys.exit(0 if lenta(A.otkuda, A.kuda, A.fps, A.crf, A.yader) else 1)
