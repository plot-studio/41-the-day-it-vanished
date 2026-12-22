"""Бумаги для стиля «Досье»: фотоотпечатки, карта города, чертёж заправки, журнал радиста, карточки.
python dosie_bumagi.py папка_вывода папка_кадров
Фото на отпечатках — наши же кадры (планета, комната); в ролике тут будут настоящие снимки с проверенными правами."""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, KADR = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kollazh', 'fonts')
MONO = os.path.join(FD, 'PTMono.ttf'); SANS = os.path.join(FD, 'Montserrat.ttf'); SERIF = os.path.join(FD, 'OldStandard-Regular.ttf')
F = lambda p, s: ImageFont.truetype(p, s)
rng = np.random.default_rng(3)


def bumaga(w, h, col=(226, 219, 200), zerno=7):
    """Лист бумаги: цвет, волокно, лёгкое пожелтение к краям."""
    a = np.ones((h, w, 3), np.float32) * np.array(col, np.float32)
    n = rng.normal(0, zerno, (h // 2 + 1, w // 2 + 1)).repeat(2, 0).repeat(2, 1)[:h, :w]
    yy, xx = np.mgrid[0:h, 0:w]; r = np.maximum(abs(xx / w - .5), abs(yy / h - .5)) * 2
    a = a + n[..., None] - (r ** 6)[..., None] * np.array([18, 22, 34])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def otpechatok(src, out, w=1800, caption=''):
    """Фотоотпечаток 3:2 с белым полем и подписью на поле."""
    im = Image.open(src).convert('RGB'); W, H = im.size; c = H * 3 / 2
    im = im.crop((int((W - c) / 2), 0, int((W + c) / 2), H)).resize((w, int(w / 1.5)), Image.LANCZOS)
    pad = int(w * .045); bg = bumaga(w + 2 * pad, int(w / 1.5) + pad * 3, (238, 236, 230), 4); bg.paste(im, (pad, pad))
    if caption: ImageDraw.Draw(bg).text((pad, int(w / 1.5) + pad + pad * .35), caption, font=F(MONO, int(pad * .62)), fill=(60, 56, 50))
    bg.save(out); return bg.size


def kartochka(text, out, sub=''):
    """Каталожная карточка 5×3 дюйма: печатный текст, синие линейки, красная верхняя."""
    w, h = 1000, 600; im = bumaga(w, h, (240, 236, 224), 5); d = ImageDraw.Draw(im)
    d.line([(0, 120), (w, 120)], fill=(200, 90, 90), width=3)
    for y in range(170, h, 56): d.line([(0, y), (w, y)], fill=(150, 180, 210), width=2)
    d.text((60, 30), text, font=F(MONO, 74), fill=(30, 28, 26))
    if sub: d.text((60, 190), sub, font=F(MONO, 40), fill=(45, 42, 38))
    im.save(out)


def karta(out):
    """Карта нашего города (та же раскладка, что в gorod.py): кварталы, река, плотина; мёртвая зона заштрихована."""
    X = [-168, -112, -56, 0, 56, 112, 168]; Y = [-94, -38, 26, 82, 138, 194]
    s = 7.; x0, y0 = -200, 360; w, h = int(400 * s), int(480 * s)
    P = lambda x, y: ((x - x0) * s, (y0 - y) * s)
    im = bumaga(w, h, (232, 224, 203), 6); d = ImageDraw.Draw(im)
    def rect(xa, ya, xb, yb, **kw):
        (a, b), (c, e) = P(xa, ya), P(xb, yb); d.rectangle([min(a, c), min(b, e), max(a, c), max(b, e)], **kw)
    rect(-176, 268, 176, 360, fill=(203, 207, 178))                          # холмы
    for k in range(9): d.line([P(-176, 290 + k * 8), P(176, 290 + k * 8 + 10 * math.sin(k))], fill=(170, 160, 125), width=2)
    rect(-176, 264, 176, 199, fill=(178, 199, 206)); rect(-6, 268, 6, 196, fill=(120, 110, 95))  # река и мост
    rect(-28, 328, 52, 318, fill=(110, 105, 98))                                # плотина
    for xa, xb in zip(X, X[1:]):
        for ya, yb in zip(Y, Y[1:]):
            rect(xa + 6.5, yb - 6.5, xb - 6.5, ya + 6.5, fill=(205, 186, 156), outline=(120, 100, 80), width=2)
    for x in X: d.line([P(x, -100), P(x, 196)], fill=(250, 246, 236), width=int(9 * s / 2))
    for y in Y: d.line([P(-176, y), P(176, y)], fill=(250, 246, 236), width=int(9 * s / 2))
    # мёртвая зона: левее границы x - .25(y-40) - 6 = 0
    m = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(m)
    gx = lambda y: 6 + .25 * (y - 40)
    dm.polygon([P(-176, -100), P(gx(-100), -100), P(gx(196), 196), P(-176, 196)], fill=255)
    hat = Image.new('L', (w, h), 0); dh = ImageDraw.Draw(hat)
    for k in range(-h, w, 26): dh.line([(k, 0), (k + h, h)], fill=255, width=5)
    sh = Image.new('RGB', (w, h), (40, 44, 58)); im = Image.composite(Image.blend(im, sh, .55), im, m)
    im = Image.composite(Image.new('RGB', (w, h), (30, 32, 40)), im, Image.fromarray((np.array(hat) * (np.array(m) / 255) * .35).astype(np.uint8)))
    d = ImageDraw.Draw(im)
    d.line([P(gx(-100), -100), P(gx(196), 196)], fill=(178, 32, 26), width=7)                # граница темноты
    d.text(P(-190, 352), 'MUNICIPAL GRID — SECTOR MAP', font=F(SERIF, 92), fill=(40, 36, 30))
    d.text(P(-190, 335), 'DARK AFTER 00:00:01', font=F(MONO, 58), fill=(150, 30, 24))
    d.text(P(120, -100), '1 : 2 000', font=F(MONO, 52), fill=(60, 54, 46))
    im.save(out); return im.size


def chertezh(out):
    """Синька: заправка в разрезе. Бак под землёй, насос электрический."""
    w, h = 2600, 1800; a = np.ones((h, w, 3), np.float32) * np.array([28, 64, 122], np.float32)
    a += rng.normal(0, 5, (h, w, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    L = (232, 240, 250); t = 4; g = 760
    for x in range(0, w, 100): d.line([(x, 0), (x, h)], fill=(52, 88, 146), width=1)
    for y in range(0, h, 100): d.line([(0, y), (w, y)], fill=(52, 88, 146), width=1)
    d.line([(150, g), (w - 150, g)], fill=L, width=t + 2)
    for x in range(160, w - 150, 40): d.line([(x, g + 4), (x - 30, g + 34)], fill=L, width=2)
    d.rounded_rectangle([700, 1080, 1900, 1480], 200, outline=L, width=t + 1)                 # бак
    d.line([(760, 1190), (1840, 1190)], fill=L, width=2)
    for x in range(780, 1840, 34): d.line([(x, 1200), (x, 1460)], fill=(120, 150, 196), width=1)
    for px_ in (900, 1550):                                                                     # колонки и трубы
        d.rectangle([px_ - 60, g - 320, px_ + 60, g], outline=L, width=t); d.rectangle([px_ - 70, g - 360, px_ + 70, g - 320], outline=L, width=t)
        d.line([(px_, g), (px_, 980)], fill=L, width=t); d.line([(px_, 980), (1250, 980)], fill=L, width=t)
    d.line([(1250, 980), (1250, 1180)], fill=L, width=t); d.rectangle([1225, 1180, 1275, 1250], outline=L, width=t)  # погружной насос
    d.line([(1275, 1215), (2150, 1215), (2150, g), (2150, 380)], fill=(255, 190, 90), width=t)        # кабель питания
    d.rectangle([2100, 300, 2200, 380], outline=(255, 190, 90), width=t)
    d.rectangle([500, g - 520, 2000, g - 480], outline=L, width=t); d.line([(560, g - 480), (560, g)], fill=L, width=t); d.line([(1940, g - 480), (1940, g)], fill=L, width=t)
    def strelka(x1, y1, x2, y2):
        d.line([(x1, y1), (x2, y2)], fill=L, width=2); an = math.atan2(y2 - y1, x2 - x1)
        for s_ in (-1, 1): d.line([(x2, y2), (x2 - 26 * math.cos(an + s_ * .4), y2 - 26 * math.sin(an + s_ * .4))], fill=L, width=2)
    f1 = F(MONO, 50); f2 = F(SANS, 64)
    d.text((240, 1560), 'UNDERGROUND TANK  30 000 L', font=f1, fill=L); strelka(700, 1590, 900, 1470)
    d.text((1380, 1300), 'SUBMERSIBLE PUMP  230 V', font=f1, fill=L); strelka(1520, 1330, 1280, 1235)
    d.text((2050, 200), 'GRID', font=f1, fill=(255, 190, 90))
    d.text((160, 70), 'FILLING STATION — SECTION A-A', font=f2, fill=L)
    d.text((160, 150), 'FUEL DOES NOT FLOW WITHOUT POWER', font=f1, fill=(255, 190, 90))
    d.rectangle([w - 820, h - 230, w - 120, h - 90], outline=L, width=3); d.text((w - 790, h - 205), 'SHEET 4 / 12', font=f1, fill=L)
    im.save(out); return im.size


def zhurnal(out):
    """Страница журнала радиста: печатные строки, ничего не ответили."""
    w, h = 1400, 1900; im = bumaga(w, h, (236, 230, 212), 6); d = ImageDraw.Draw(im)
    d.text((90, 70), 'STATION LOG', font=F(SERIF, 96), fill=(36, 32, 28))
    for k, y in enumerate(range(260, h - 80, 78)): d.line([(70, y), (w - 70, y)], fill=(150, 170, 190), width=2)
    d.line([(300, 200), (300, h - 80)], fill=(200, 90, 90), width=2)
    rows = [('DAY 1', '21:40  CQ CQ — NO REPLY'), ('', '22:15  CQ CQ — NO REPLY'), ('', '23:50  CQ — NOTHING'), ('DAY 2', '06:10  CQ CQ — NO REPLY'), ('', '20:30  BATTERY 11.9 V'),
            ('DAY 3', '21:05  CQ CQ — NO REPLY'), ('', '21:40  CQ CQ CQ'), ('DAY 4', '07:00  BATTERY 11.6 V')]
    f = F(MONO, 50)
    for k, (a, b) in enumerate(rows):
        y = 260 + k * 78 - 58; d.text((90, y), a, font=f, fill=(40, 36, 32)); d.text((330, y), b, font=f, fill=(40, 36, 32))
    im.save(out); return im.size


if __name__ == '__main__':
    otpechatok(os.path.join(KADR, 'k_planeta.png'), os.path.join(OUT, 'foto_planeta.png'), caption='NIGHT SIDE   T - 3 SEC')
    otpechatok(os.path.join(KADR, 'b_starik.png'), os.path.join(OUT, 'foto_starik.png'), caption='APT 9-3   NIGHT 1')
    karta(os.path.join(OUT, 'karta.png')); chertezh(os.path.join(OUT, 'chertezh.png')); zhurnal(os.path.join(OUT, 'zhurnal.png'))
    kartochka('T + 1 SEC', os.path.join(OUT, 'kart_1sec.png'), 'ALL GRIDS DOWN')
    kartochka('DAY 3', os.path.join(OUT, 'kart_day3.png'), 'FUEL: UNDERGROUND')
    kartochka('NIGHT 1', os.path.join(OUT, 'kart_night1.png'), 'ONE WINDOW LIT')
    kartochka('T - 3 SEC', os.path.join(OUT, 'kart_minus3.png'), 'EARTH, NIGHT SIDE')
    print('gotovo')
