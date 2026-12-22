"""Табло мира поверх кадра: сколько прошло времени и какие из десяти вещей ещё работают.
python tablo.py вход.png выход.png стиль сцена
стиль: rentgen (белый, янтарная точка = ток есть) | kino (тонкий белый)
сцена: planeta (обратный отсчёт) | volna (1 SEC) | starik (NIGHT 1) | zapravka (DAY 3)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT, STIL, SC = sys.argv[1:5]
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kollazh', 'fonts')
VESHCHI = ['ELEVATOR', 'CARD', 'PHONE', 'RADIO', 'WATER', 'TOILET', 'FRIDGE', 'FUEL', 'HEAT', 'HOSPITAL']
SOST = {   # x — выбыла, ! — выбывает сейчас, остальное работает (по сценарию №1)
    'volna': {'ELEVATOR': '!'},
    'starik': {'ELEVATOR': 'x', 'CARD': 'x', 'PHONE': '!'},
    'zapravka': {k: 'x' for k in ('ELEVATOR', 'CARD', 'PHONE', 'WATER', 'TOILET', 'FRIDGE')} | {'FUEL': '!'},
}
VREMYA = {'planeta': '1', 'volna': '1 SEC', 'starik': 'NIGHT 1', 'zapravka': 'DAY 3'}
JANTAR = (255, 160, 60); KRASN = (255, 92, 70)


def shrift(ves, size):
    f = ImageFont.truetype(os.path.join(FD, 'Montserrat.ttf'), size); f.set_variation_by_name(ves); return f


im = Image.open(SRC).convert('RGB'); W, H = im.size; k = W / 1920
sl = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sl)
ves_big = 'SemiBold' if STIL == 'rentgen' else 'Light'; ves_sm = 'SemiBold' if STIL == 'rentgen' else 'Regular'

if SC == 'planeta':                                        # обратный отсчёт таймером: «1» одна читалась как скобка
    x0, y0 = int(80 * k), int(60 * k)
    d.text((x0, y0), 'SECONDS TO BLACKOUT', font=shrift(ves_sm, int(26 * k)), fill=(*JANTAR, 235) if STIL == 'rentgen' else (255, 255, 255, 190))
    d.text((x0 - int(6 * k), y0 + int(30 * k)), '00:01', font=shrift('Light' if STIL == 'kino' else 'Regular', int(150 * k)), fill=(255, 255, 255, 240))
else:
    # время с момента исчезновения: левый верхний угол; «T +» зритель не понял, поэтому словами
    x0, y0 = int(70 * k), int(56 * k)
    d.text((x0, y0), 'SINCE THE GRID DIED', font=shrift(ves_sm, int(22 * k)), fill=(*JANTAR, 230) if STIL == 'rentgen' else (255, 255, 255, 170))
    d.text((x0 - int(4 * k), y0 + int(26 * k)), VREMYA[SC], font=shrift(ves_big, int(84 * k)), fill=(255, 255, 255, 245))
    # счёт крупно: ряд плашек на телефоне не читается, а «7 OF 10» читается
    ost = sum(1 for v in VESHCHI if SOST[SC].get(v, '') == '')
    d.text((x0, y0 + int(126 * k)), f'{ost} OF 10 STILL WORK', font=shrift(ves_sm, int(34 * k)), fill=(255, 255, 255, 235))
    # десять вещей внизу
    st = SOST[SC]; f = shrift(ves_sm, int(19 * k)); pad = int(14 * k); gap = int(10 * k); hh = int(44 * k)
    ws = [d.textlength(v, font=f) + pad * 2 + (int(16 * k) if STIL == 'rentgen' else int(14 * k)) for v in VESHCHI]
    x = (W - sum(ws) - gap * 9) / 2; y = H - int(92 * k)
    for v, w in zip(VESHCHI, ws):
        s = st.get(v, '')
        if STIL == 'rentgen':
            fill = (255, 255, 255, 46) if s != 'x' else (0, 0, 0, 70); out = (255, 255, 255, 120) if s == '' else (*KRASN, 230) if s == '!' else (255, 255, 255, 40)
            d.rounded_rectangle([x, y, x + w, y + hh], radius=hh // 2, fill=fill, outline=out, width=max(1, int(2 * k)))
            cx, cy = x + pad + int(5 * k), y + hh / 2; r = int(5 * k)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*JANTAR, 255) if s == '' else (*KRASN, 255) if s == '!' else (120, 120, 120, 200))
            tx = x + pad + int(16 * k)
        else:
            d.rounded_rectangle([x, y, x + w, y + hh], radius=int(6 * k), fill=(0, 0, 0, 60), outline=(255, 255, 255, 110 if s == '' else 40) if s != '!' else (*KRASN, 220), width=max(1, int(1.5 * k)))
            cx, cy = x + pad + int(4 * k), y + hh / 2; r = int(4 * k)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 230) if s == '' else None, outline=(255, 255, 255, 140) if s == 'x' else (*KRASN, 255) if s == '!' else None, width=max(1, int(1.5 * k)))
            tx = x + pad + int(14 * k)
        col = (255, 255, 255, 235) if s == '' else (*KRASN, 255) if s == '!' else (255, 255, 255, 95)
        ty = y + (hh - int(19 * k)) / 2 - int(2 * k); d.text((tx, ty), v, font=f, fill=col)
        if s: tw = d.textlength(v, font=f); d.line([(tx - int(2 * k), y + hh / 2), (tx + tw + int(2 * k), y + hh / 2)], fill=col, width=max(1, int(2 * k)))
        x += w + gap
# мягкая тень под табло, чтобы читалось на светлом
ten = sl.split()[3].filter(ImageFilter.GaussianBlur(6 * k)).point(lambda a: int(a * .55))
im = Image.composite(Image.new('RGB', im.size, (0, 0, 0)), im, ten); im.paste(sl, (0, 0), sl); im.save(OUT, quality=92)
