"""Мультик или съёмка: сравнить свой кадр с настоящими снимками того же места.

    python src/kino/proverka_kadra.py DO.png [ещё кадры] --snimki materials/_large/etalony/perehod      кадр до плёнки: зерно обманывает замер
    python src/kino/proverka_kadra.py GOTOVYJ.png --snimki materials/_large/etalony/perehod --paket materials/_large/kritik/perehod-03      готовый кадр с плёнкой: только собрать папку для критика
    python src/kino/proverka_kadra.py --zhizn A.png B.png      камера стоит, между кадрами полсекунды: что в мире движется само
    python src/kino/proverka_kadra.py --odin-film *.png --list list.jpg      одна ли у кадров плёнка; день, ночь с подземкой и космос — отдельными запусками

Нужны numpy и Pillow. Подписей и счётчика на кадре нет.
Код выхода: 0 — прошёл, 1 — мультик, 2 — ошибка запуска. Прошёл — ещё не значит хорош: дальше смотрит критик.
"""
import sys, os, glob, random
import numpy as np
from PIL import Image

for p in (sys.stdout, sys.stderr): p.reconfigure(encoding='utf-8')
PLOSCHAD, B = 200_000, 12                       # все картинки приводим к одной площади, меряем клетками 12 на 12 точек
# Без снимков — запасные пороги. Замер 23.12.2026: 50 снимков и 16 картинок простой графики, docs/research/zamer-multik.md
ZAPAS = dict(detali=18., naklon=-1.45, gladko=12., yarko=20.)


def chitat(put):
    im = Image.open(put).convert('RGB'); k = (PLOSCHAD / (im.width * im.height)) ** .5
    return np.asarray(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS), np.float32)


def kletki(a): h, w = a.shape[0] // B, a.shape[1] // B; return a[:h * B, :w * B].reshape(h, B, w, B, *a.shape[2:]).swapaxes(1, 2)


def nebo(sd, cv):
    """Гладкая область, которая касается верхнего края: небо в счёт не идёт."""
    H, W = sd.shape; z = np.zeros((H, W), bool); st = [(0, x) for x in range(W) if sd[0, x] < 6]
    for q in st: z[q] = True
    while st:
        y, x = st.pop()
        for v, u in ((y, x + 1), (y, x - 1), (y + 1, x), (y - 1, x)):
            if 0 <= v < H and 0 <= u < W and not z[v, u] and sd[v, u] < 6 and np.abs(cv[v, u] - cv[y, x]).max() < 14: z[v, u] = True; st.append((v, u))
    return z


def zamer(d):
    H, W, _ = d.shape; Y = d @ np.array([.2126, .7152, .0722], np.float32); b = kletki(Y); h, w = b.shape[:2]; sd = b.reshape(h, w, -1).std(-1); z = ~nebo(sd, kletki(d).reshape(h, w, -1, 3).mean(2))
    if z.sum() < 20: return None
    L = np.zeros_like(Y); L[1:-1, 1:-1] = np.abs(4 * Y[1:-1, 1:-1] - Y[1:-1, :-2] - Y[1:-1, 2:] - Y[:-2, 1:-1] - Y[2:, 1:-1]); lap = kletki(L).reshape(h, w, -1).mean(-1)
    m = np.repeat(np.repeat(z, B, 0), B, 1); D = d[:h * B, :w * B][m]; mx, mn = D.max(1), D.min(1); n = 256; ok = np.hanning(n); sp = np.zeros(97); k = 0
    stroki = [Y[r, x:x + n] for r in range(5, H, max(6, H // 40)) for x in {(W - n) // 4, 3 * (W - n) // 4} if W >= n] + [Y[y:y + n, c] for c in range(5, W, 14) for y in {H - n} if H >= n]
    for v in stroki: sp += np.abs(np.fft.rfft((v - v.mean()) * ok))[:97] ** 2; k += 1
    ks = np.arange(6, 97)
    return dict(detali=float(np.median(lap[z])), naklon=float(np.polyfit(np.log(ks), np.log(sp[6:97] / max(k, 1) + 1e-9), 1)[0]), gladko=float(100 * (sd[z] < 2).mean()), yarko=float(100 * ((mx > 90) & ((mx - mn) > .6 * mx)).mean()))


CHTO = dict(
    detali=('мелких деталей', 'поверхности пустые. Возьми сканированные материалы и готовые модели, добавь мелочь, грязь и рельеф'),
    naklon=('деталей разного размера', 'есть крупное, нет среднего и мелкого: рамы, швы, провода, трещины, сор'),
    gladko=('гладких пятен, %', 'плоскости одного цвета. Нужны разброс тона, потёки, пятна, отражения'),
    yarko=('ядовито-ярких точек, %', 'цвета как в игрушке. Приглуши всё, кроме одного-двух цветных пятен'))


def norma(snimki):
    v = [r for r in map(lambda f: zamer(chitat(f)), snimki) if r]
    if not v: return dict(ZAPAS), 'запасные пороги: снимков нет, замер грубый'
    s = {k: float(np.median([r[k] for r in v])) for k in v[0]}
    return dict(detali=.6 * s['detali'], naklon=s['naklon'] - .25, gladko=2 * s['gladko'] + 5, yarko=s['yarko'] + 10), f'снимков: {len(v)}'


def sudit(kadr, por):
    r = zamer(chitat(kadr))
    if r is None: print(f'{kadr}: почти весь кадр — небо, мерить нечего'); return True
    plohie = [k for k in r if (r[k] < por[k] if k in ('detali', 'naklon') else r[k] > por[k])]; print(f"\n{kadr}: {'МУЛЬТИК' if plohie else 'похоже на съёмку'}")
    for k, x in r.items(): print(f"  {'✗' if k in plohie else '✓'} {CHTO[k][0]:<26} {x:8.2f}   {'не меньше' if k in ('detali', 'naklon') else 'не больше'} {por[k]:.2f}" + (f' — {CHTO[k][1]}' if k in plohie else ''))
    return not plohie


def zhizn(a, b):
    """Камера стоит, прошло полсекунды. Сколько клеток изменилось и есть ли движение в каждой трети кадра."""
    A, C = chitat(a), chitat(b)
    if A.shape != C.shape: print('кадры разного размера'); return False
    d = kletki(np.abs(A - C).mean(-1)); h, w = d.shape[:2]; z = d.reshape(h, w, -1).mean(-1) > 2.; dolya = 100 * z.mean(); tr = [100 * z[h * i // 3:h * (i + 1) // 3].mean() for i in range(3)]; ok = dolya >= 10 and min(tr) >= 2
    print(f"движется {dolya:.0f} % кадра; верх {tr[0]:.0f} %, середина {tr[1]:.0f} %, низ {tr[2]:.0f} % — " + ('мир живой' if ok else 'мир мёртвый: нужны ветер, пыль, тени облаков, вода, птицы. Норма: не меньше 10 % кадра и 2 % в каждой трети')); return ok


PLYONKA = dict(chyornoe=('уровень чёрного', 20.), vybito=('выбито в белое, %', 3.), nasyshchennost=('насыщенность, %', 14.), kontrast=('перепад светлоты', 50.), teplo=('свет теплее тени', 14.))   # второе число — допуск


def plyonka(put):
    """Приметы плёнки, которые не зависят от места съёмки."""
    d = chitat(put); y = d @ np.array([.2126, .7152, .0722], np.float32); mx, mn = d.max(-1), d.min(-1); teplo = (d[..., 0] - d[..., 2]) / (d[..., 0] + d[..., 2] + 8) * 100; a, b, c, e = np.percentile(y, (1, 25, 80, 99))
    return dict(chyornoe=float(a), vybito=float(100 * (mn >= 252).mean()), nasyshchennost=float(100 * ((mx - mn) / (mx + 1))[mx > 40].mean()) if (mx > 40).any() else 0., kontrast=float(e - a), teplo=float(teplo[y >= c].mean() - teplo[y <= b].mean()))


def odin_film(kadry, list_):
    """Сверить плёнку всех кадров с серединой по ролику. Выбился — значит, прошёл мимо общего набора."""
    v = [plyonka(k) for k in kadry]; sr = {k: float(np.median([x[k] for x in v])) for k in PLYONKA}; chuzhie = 0
    print('середина по ролику: ' + ', '.join(f'{n} {sr[k]:.1f}' for k, (n, _) in PLYONKA.items()))
    for f, x in zip(kadry, v):
        p = [f"{n} {x[k]:.1f}" for k, (n, d) in PLYONKA.items() if abs(x[k] - sr[k]) > d]; chuzhie += len(p) > 1; print(f"{('✓ свой', '· проверь', '✗ чужой')[min(2, len(p))]:<10} {os.path.basename(f)}" + (' — ' + '; '.join(p) if p else ''))
    if list_:
        n = min(9, len(kadry)); w, h = 216, 384; L = Image.new('RGB', (w * n, h * ((len(kadry) + n - 1) // n)), (20, 20, 20))
        for i, f in enumerate(kadry): im = Image.open(f).convert('RGB'); im.thumbnail((w, h), Image.LANCZOS); L.paste(im, (i % n * w, i // n * h))
        L.save(list_, quality=92); print('общий лист:', list_)
    print('последнее слово — за глазом: открой общий лист'); return not chuzhie


def paket(kadr, snimki, kuda):
    """Папка для критика: свой кадр и три снимка вперемешку в размере телефона, полный кадр, шесть кусков в натуральную величину.
    Где свой кадр — в файле рядом с папкой: критику его не показывай."""
    im = Image.open(kadr).convert('RGB'); W, H = im.size; os.makedirs(kuda, exist_ok=True); im.save(os.path.join(kuda, 'kadr.png'))
    def malenkij(i): w, h = i.size; k = min(w / W, h / H); a, b = W * k, H * k; return i.crop((int((w - a) / 2), int((h - b) / 2), int((w + a) / 2), int((h + b) / 2))).resize((270, round(270 * H / W)), Image.LANCZOS)
    vse = [('СВОЙ КАДР', im)] + [(os.path.basename(f), Image.open(f).convert('RGB')) for f in random.sample(snimki, min(3, len(snimki)))]; random.shuffle(vse)
    for i, (_, x) in enumerate(vse, 1): malenkij(x).save(os.path.join(kuda, f'{i}.jpg'), quality=92)
    open(kuda.rstrip('/\\') + '-klyuch.txt', 'w', encoding='utf-8').write('\n'.join(f'{i}.jpg — {n}' for i, (n, _) in enumerate(vse, 1)) + '\n')
    d = np.asarray(im, np.float32); Y = d @ np.array([.2126, .7152, .0722], np.float32); b = kletki(Y); sd = b.reshape(*b.shape[:2], -1).std(-1); n = nebo(sd, kletki(d).reshape(*sd.shape, -1, 3).mean(2)); s = min(480, W // 2); okna = []
    for y in range(0, H - s + 1, s // 3):
        for x in range(0, W - s + 1, s // 4):
            q = np.s_[y // B:(y + s) // B, x // B:(x + s) // B]
            if n[q].mean() < .35: okna.append((float((sd[q] < 4).mean()), float(sd[q].mean()), x, y))
    ryad = sorted(okna, key=lambda o: -o[0]) if okna else [(0, 0, 0, 0)]; kontrast = sorted(okna, key=lambda o: -o[1]); seredina = sorted(okna, key=lambda o: abs(o[2] + s / 2 - W / 2) + abs(o[3] + s / 2 - H * .45)); niz = sorted(okna, key=lambda o: -o[3]); vzyato = []
    for spisok, skolko in ((seredina, 1), (ryad, 2), (kontrast, 2), (niz, 1)):                      # самые пустые места, самые пёстрые, середина и низ
        for o in spisok:
            if skolko and all(abs(o[2] - v[2]) + abs(o[3] - v[3]) > s * .6 for v in vzyato): vzyato.append(o); skolko -= 1
    for i, (_, _, x, y) in enumerate(vzyato, 1): im.crop((x, y, x + s, y + s)).save(os.path.join(kuda, f'kusok-{i}.png'))
    print(f'папка для критика: {kuda} — картинок {len(vse)}, кусков {len(vzyato)}')


if __name__ == '__main__':
    a = sys.argv[1:]; kuda = None
    if '--paket' in a: k = a.index('--paket'); kuda = (a[k + 1:k + 2] or [None])[0]; del a[k:k + 2]
    try:
        if a[:1] == ['--zhizn'] and len(a) == 3: sys.exit(0 if zhizn(a[1], a[2]) else 1)
        if a[:1] == ['--odin-film']:
            i = a.index('--list') if '--list' in a else len(a); kadry = [f for x in a[1:i] for f in (sorted(glob.glob(x)) or [x])]
            if len(kadry) < 3: print('нужно не меньше трёх кадров'); sys.exit(2)
            sys.exit(0 if odin_film(kadry, (a[i + 1:i + 2] or [None])[0]) else 1)
        i = a.index('--snimki') if '--snimki' in a else len(a); kadry = a[:i]; papka = a[i + 1] if i + 1 < len(a) else None
        if not kadry: print(__doc__); sys.exit(2)
        if papka and not os.path.isdir(papka): print('нет папки со снимками:', papka); sys.exit(2)
        snimki = [f for f in sorted(glob.glob(os.path.join(papka, '*'))) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))] if papka else []
        if kuda:
            if not snimki: print('без снимков критику не с чем сравнить: добавь --snimki ПАПКА'); sys.exit(2)
            paket(kadry[0], snimki, kuda); sys.exit(0)
        por, otkuda = norma(snimki); print(otkuda); res = [sudit(k, por) for k in kadry]; sys.exit(0 if all(res) else 1)
    except (OSError, ValueError) as e: print('ошибка:', e); sys.exit(2)
