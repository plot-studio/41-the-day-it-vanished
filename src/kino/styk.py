"""Проверка стыков в черновике и в готовом ролике. Правила — docs/brief/perehody.md.

    python src/kino/styk.py rolik.mp4 --styki 2.80,3.80,6.00 --listy materials/_large/kritik/styki      по полосе на стык, без подсказок: для критика
    python src/kino/styk.py rolik.mp4 --styki 2.80,3.80 --sklejki 29.1,33.3,36.6      задуманные склейки: шов в них разрешён

Нужны ffmpeg, numpy, Pillow. Код 0 — чисто, 1 — есть что чинить, 2 — ошибка в запуске.
Замер ловит явный шов, излом движения, скачок света, повтор кадра и опасные мигания. Красив ли переход и понятна ли мысль, решает критик.
"""
import argparse, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

W, H = 90, 160
OKNO = np.outer(np.hanning(H), np.hanning(W)).astype(np.float32)
MASSHTABY = np.exp(np.linspace(-.06, .06, 13))


def kadry(mp4):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', mp4], capture_output=True, text=True)
    if p.returncode or '/' not in p.stdout: print('ролик не открылся:', mp4, p.stderr.strip()); sys.exit(2)
    a, b = p.stdout.strip().strip(',').split('/')[:2]; fps = float(a) / float(b)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', f'scale={W}:{H}:flags=area', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3), fps


def naezd(a, s):
    """Тот же кадр, увеличенный в s раз вокруг середины."""
    y, x = np.clip(H / 2 + (np.arange(H) - H / 2) / s, 0, H - 1.001), np.clip(W / 2 + (np.arange(W) - W / 2) / s, 0, W - 1.001); i, j = y.astype(int), x.astype(int); u, v = (y - i)[:, None], x - j
    return (a[i][:, j] * (1 - v) + a[i][:, j + 1] * v) * (1 - u) + (a[i + 1][:, j] * (1 - v) + a[i + 1][:, j + 1] * v) * u


def dvizhenie(a, b):
    """Сдвиг и наезд от кадра a к кадру b, проценты ширины за кадр, и то, что движением не объяснилось."""
    B = np.fft.fft2((b - b.mean()) * OKNO); luchshee = None
    for s in MASSHTABY:
        p = naezd(a, s); R = B * np.conj(np.fft.fft2((p - p.mean()) * OKNO)); r = np.fft.ifft2(R / (np.abs(R) + 1e-9)).real; k = np.unravel_index(r.argmax(), r.shape)
        if luchshee is None or r[k] > luchshee[0]: luchshee = (r[k], (k[0] + H // 2) % H - H // 2, (k[1] + W // 2) % W - W // 2, s, p)
    _, dy, dx, s, p = luchshee
    return np.array([dx / W * 100, dy / W * 100, np.log(s) * H / 2 / W * 100]), float(np.abs(b - np.roll(p, (dy, dx), (0, 1)))[max(4, dy):H + min(-4, dy), max(4, dx):W + min(-4, dx)].mean())


def migania(g, fps):
    """Больше трёх вспышек за секунду, когда четверть кадра разом светлеет или темнеет: опасно для зрителей с эпилепсией."""
    y = g[:, :H // 10 * 10].reshape(len(g), 16, 10, 9, 10).mean((2, 4)).reshape(len(g), -1); y = np.where(y <= .04045, y / 12.92, ((y + .055) / 1.055) ** 2.4); r = max(1, int(round(fps / 12))); d = np.zeros_like(y); d[r:] = y[r:] - y[:-r]
    temno = np.minimum(y, np.r_[y[:r], y[:-r]]) < .8; vverh, vniz = ((d >= .1) & temno).mean(1) >= .25, ((d <= -.1) & temno).mean(1) >= .25; smeny, znak = [], 0
    for k in range(len(y)):
        s = 1 if vverh[k] else -1 if vniz[k] else 0
        if s and s != znak: smeny.append(k); znak = s
    return [round(a / fps, 2) for a, b in zip(smeny, smeny[6:]) if b - a <= fps]


def polosa(mp4, pervyj, fps, kuda):
    """Двенадцать кадров подряд в размере телефона, шесть в ряд. На них только номер: где шов, критик ищет сам."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, (pervyj - .5) / fps):.4f}', '-i', mp4, '-vf', 'scale=270:480', '-frames:v', '12', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    K = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270, 3); L = Image.new('RGB', (6 * 276, 2 * 500), (20, 20, 20)); D = ImageDraw.Draw(L)
    for j, k in enumerate(K): L.paste(Image.fromarray(k), (j % 6 * 276, j // 6 * 500 + 18)); D.text((j % 6 * 276 + 4, j // 6 * 500 + 4), str(j + 1), fill=(230, 230, 230))
    L.save(kuda, quality=92)


def main():
    A = argparse.ArgumentParser(); A.add_argument('mp4'); A.add_argument('--styki', default=''); A.add_argument('--sklejki', default=''); A.add_argument('--listy', help='папка для полос'); A = A.parse_args()
    F, fps = kadry(A.mp4); g = (F @ np.array([.2126, .7152, .0722], np.float32)) / 255; n = len(g); d = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]; svet = g.mean((1, 2)); teplo = (F[..., 0].astype(np.float32) - F[..., 2]).mean((1, 2)) / 255; ploho = 0
    chisla = lambda s: [float(x) for x in s.split(',') if x.strip()]; sklejki = chisla(A.sklejki); styki = sorted(chisla(A.styki) + sklejki); print(f'{n} кадров, {fps:g} к/с, {n / fps:.2f} с')
    if A.listy: os.makedirs(A.listy, exist_ok=True)
    for T in styki:
        c = int(round(T * fps)); a, b = max(1, c - 9), min(n - 1, c + 9); M = {k: dvizhenie(g[k - 1], g[k]) for k in range(a, b + 1)}; v = lambda ks: np.median([M[k][0] for k in ks if k in M] or [np.zeros(3)], 0); do, posle = v(range(c - 8, c - 2)), v(range(c + 3, c + 9)); s1, s2 = np.linalg.norm(do), np.linalg.norm(posle); beda, zadumano = [], any(abs(T - x) < .02 for x in sklejki)
        shvy = [k for k in range(a, b + 1) if d[k] > .045 and M[k][1] > .03 and d[k] > 2.4 * np.median(np.r_[d[max(1, k - 3):k], d[k + 1:k + 4]])]
        if shvy and not zadumano: beda.append('шов виден: ' + ', '.join(f'{k / fps:.2f} с' for k in shvy))
        if min(s1, s2) > .35:
            ugol = np.degrees(np.arccos(np.clip(do @ posle / s1 / s2, -1, 1)))
            if ugol > 70: beda.append(f'направление сломалось на {ugol:.0f}°')
        if max(s1, s2) > .6 and not .33 < (s1 + .2) / (s2 + .2) < 3: beda.append(f'скорость сломалась: {s1:.1f} → {s2:.1f} % ширины за кадр')
        for x, imya, porog in ((svet, 'свет', .07), (teplo, 'цвет', .05)):
            sk = np.abs(np.diff(x[a - 1:b + 1])); k = int(sk.argmax())
            if sk[k] > porog and sk[k] > 2.4 * np.median(np.delete(sk[max(0, k - 3):k + 4], min(k, 3))) and not zadumano: beda.append(f'{imya} скакнул на {(a + k) / fps:.2f} с')
        ploho += bool(beda); print(f"{'✗' if beda else '✓'} {T:6.2f}{' склейка' if zadumano else ''}  " + ('; '.join(beda) or 'чисто'))
        if A.listy: k0 = min(max(0, c - 6), max(0, n - 12)); f = os.path.join(A.listy, f'styk-{T:05.2f}.jpg'); polosa(A.mp4, k0, fps, f); print(f'          полоса: {f}, кадр 1 — это {k0 / fps:.2f} с')
    povtory = [k for k in range(2, n - 2) if d[k] < .0012 and np.median(np.r_[d[max(1, k - 4):k], d[k + 1:k + 5]]) > .004]; mig = migania(g, fps)
    for chto, x in (('повтор кадра', [round(k / fps, 2) for k in povtory]), ('больше трёх вспышек за секунду, начиная с', mig)):
        if x: ploho += 1; print(f'✗ {chto}: ' + ', '.join(map(str, x[:12])))
    sys.exit(1 if ploho else 0)


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    main()
