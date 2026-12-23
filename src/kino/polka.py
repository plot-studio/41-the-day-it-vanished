"""Полка: готовые модели, материалы, небо и целые сцены вместо простых фигур. Вход и оплата не нужны.

    python src/kino/polka.py najti violin                  лист миниатюр и список: выбери глазами
    python src/kino/polka.py vzyat <код с листа>           скачать модель
    python src/kino/polka.py vzyat fire_hydrant asphalt_02 pump_station --razmer 2k      то же из Poly Haven по имени
    python src/kino/polka.py scena hidden_alley            готовая сцена Poly Haven целиком
    python src/kino/polka.py vsyo                          собрать полку заново на другом устройстве

Ключ --proba показывает адреса и размеры и ничего не скачивает.
Модели из таблицы docs/brief/mir.md записаны в src/kino/podbor.json: автор, лицензия и путь известны, сайт Sketchfab для них не нужен.
Скачанное лежит в materials/_large/assets/, список — в src/kino/polka.json, автор и лицензия сами попадают в docs/research/CREDITS.md.
Слова для поиска — любые английские: "cooling tower", cockpit, "subway station". Не нашлось — смени слово, а не лепи.
"""
import argparse, gzip, hashlib, io, json, os, re, shutil, sys, time, urllib.error, urllib.parse, urllib.request

for p in (sys.stdout, sys.stderr): p.reconfigure(encoding='utf-8', line_buffering=True)
KOREN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VESHCHI, KESH, LISTY = (os.path.join(KOREN, 'materials', '_large', x) for x in ('assets', 'cache', 'polka'))
SPISOK, PODBOR, AVTORY = os.path.join(KOREN, 'src', 'kino', 'polka.json'), os.path.join(KOREN, 'src', 'kino', 'podbor.json'), os.path.join(KOREN, 'docs', 'research', 'CREDITS.md')
OBJ, OCENKI = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/', 'https://huggingface.co/datasets/cindyxl/ObjaversePlusPlus/resolve/main/annotated_800k.json'
SCENY = {'hidden_alley': '1,5 ГБ', 'pine_forest': '2,7 ГБ', 'verdant_trail': '1,9 ГБ', 'namaqualand': '1,1 ГБ', 'the_shed': '2,2 ГБ', 'moon': '3,4 ГБ'}


def otkryt(url, otkuda=0):
    h = {'User-Agent': 'asset-shelf/1.0'}
    if otkuda: h['Range'] = f'bytes={otkuda}-'
    for raz in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404, 410, 416) or raz == 3: raise
            if e.code == 429: print('  сайт просит подождать, жду минуту'); time.sleep(60)
        except OSError:
            if raz == 3: raise
        time.sleep(2 + 4 * raz)


def spros(url): return json.loads(otkryt(url).read())


def skachat(url, put, razmer=None, md5=None):
    """С докачкой после обрыва и сверкой размера и суммы."""
    if os.path.exists(put) and (not razmer or os.path.getsize(put) == razmer): return put
    if not razmer: razmer = int(otkryt(url).headers.get('Content-Length') or 0)
    os.makedirs(os.path.dirname(put), exist_ok=True); chast = put + '.part'
    for raz in range(6):
        est = os.path.getsize(chast) if os.path.exists(chast) else 0
        try:
            with otkryt(url, est) as r, open(chast, 'ab' if est and r.status == 206 else 'wb') as f: shutil.copyfileobj(r, f, 1 << 20)
            if not razmer or os.path.getsize(chast) == razmer: break
        except (OSError, urllib.error.URLError) as e: print('  обрыв, продолжаю:', e)
        time.sleep(3 + 5 * raz)
    if razmer and os.path.getsize(chast) != razmer: raise OSError(f'не докачалось: {url}')
    if md5:
        s = hashlib.md5()
        with open(chast, 'rb') as f:
            for k in iter(lambda: f.read(1 << 20), b''): s.update(k)
        if s.hexdigest() != md5: os.remove(chast); raise OSError(f'файл повреждён: {url}')
    os.replace(chast, put); return put


def zapisat(kod, chto, avtor, licenziya, stranica, fayl):
    """Строка в список полки и строка об авторе."""
    d = json.load(open(SPISOK, encoding='utf-8')) if os.path.exists(SPISOK) else {}
    d[kod] = dict(chto=chto, avtor=avtor, licenziya=licenziya, stranica=stranica, fayl=os.path.relpath(fayl, KOREN).replace(os.sep, '/'))
    json.dump(d, open(SPISOK, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    os.makedirs(os.path.dirname(AVTORY), exist_ok=True); t = open(AVTORY, encoding='utf-8').read() if os.path.exists(AVTORY) else '# Чужие материалы и лицензии\n'
    if stranica not in t: open(AVTORY, 'w', encoding='utf-8', newline='\n').write(t.rstrip('\n') + f'\n- {chto} — {avtor}, {licenziya}, {stranica}\n')


# ---------- Poly Haven: всё CC0 ----------
def poly(imya, razmer, proba):
    F = spros('https://api.polyhaven.com/files/' + imya); papka = os.path.join(VESHCHI, 'polyhaven', imya); vid = 'hdri' if 'hdri' in F else 'blend' if 'blend' in F else 'gltf'
    r = razmer if razmer in F[vid] else sorted(F[vid], key=lambda x: int(x[:-1]))[0]; q = F[vid][r]; g = q.get('hdr') or q.get('exr') or q.get('blend') or q.get('gltf')
    fayly = [(g['url'], os.path.basename(g['url']), g['size'], g.get('md5'))] + [(b['url'], a, b['size'], b.get('md5')) for a, b in g.get('include', {}).items()]
    print(f"{imya}: {vid} {r}, файлов {len(fayly)}, {sum(x[2] for x in fayly) / 1e6:.1f} МБ — {g['url']}")
    if proba: return
    for u, put, n, md in fayly:
        if '..' in put or os.path.isabs(put): raise ValueError('странный путь: ' + put)
        skachat(u, os.path.join(papka, put), n, md)
    a = spros('https://api.polyhaven.com/info/' + imya); zapisat(imya, a['name'], ', '.join(a.get('authors', {})) or 'Poly Haven', 'CC0', 'https://polyhaven.com/a/' + imya, os.path.join(papka, fayly[0][1])); print('  готово:', papka)


def scena(imya, proba):
    if imya not in SCENY: sys.exit('есть сцены: ' + ', '.join(f'{a} ({b})' for a, b in SCENY.items()))
    u = f'https://dl.polyhaven.org/file/ph-assets/Scenes/{imya}.zip'; print(imya, SCENY[imya], u)
    if proba: return
    f = skachat(u, os.path.join(VESHCHI, 'sceny', imya + '.zip')); shutil.unpack_archive(f, os.path.join(VESHCHI, 'sceny', imya))
    zapisat('scena:' + imya, 'сцена ' + imya, 'Poly Haven', 'CC0', 'https://polyhaven.com/collections/' + imya, f); print('  готово:', os.path.join(VESHCHI, 'sceny', imya))


# ---------- Objaverse: модели Sketchfab с лицензией CC BY и CC0 ----------
def puti():
    """Что лежит в Objaverse и скачивается без входа: код модели → путь к файлу."""
    return json.loads(gzip.decompress(open(skachat(OBJ + 'object-paths.json.gz', os.path.join(KESH, 'puti.json.gz')), 'rb').read()))


def zapis(d, licenziya):
    mini = sorted(d['thumbnails']['images'], key=lambda i: abs(i['width'] - 256))
    return dict(kod=d['uid'], imya=d['name'], avtor=d['user']['username'], licenziya=licenziya, granej=d.get('faceCount') or 0, nravitsya=d.get('likeCount') or 0, mini=mini[0]['url'] if mini else None)


def poisk(slovo, avtor, stranic):
    """Модели Sketchfab по словам: только лицензии CC BY и CC0 и только те, что лежат в Objaverse."""
    est, M, vsego = puti(), {}, 0
    for lic, imya in (('by', 'CC BY 4.0'), ('cc0', 'CC0')):
        q = dict(type='models', q=slovo, downloadable='true', license=lic, count=24, **({'user': avtor} if avtor else {})); u = 'https://api.sketchfab.com/v3/search?' + urllib.parse.urlencode(q)
        for _ in range(stranic):
            d = spros(u); vsego += len(d['results']); M.update({r['uid']: zapis(r, imya) for r in d['results'] if r['uid'] in est}); u = d.get('next')
            if not u: break
            time.sleep(1)
    print(f'найдено {vsego}, без входа скачиваются {len(M)}'); return M


def najti(slovo, skolko, bez_ocenok, avtor, stranic):
    M = poisk(slovo, avtor, stranic)
    if M and not bez_ocenok:                                                             # разметка качества, один раз 239 МБ: мультяшные и пустые отсеиваются до показа
        with open(skachat(OCENKI, os.path.join(KESH, 'ocenki.json')), encoding='utf-8') as f: O = {x['UID']: x for x in json.load(f) if x['UID'] in M}
        horosh = lambda x: x['style'] in ('realistic', 'scanned') and x['score'] >= 2 and x['is_single_color'] == 'false'; M = {k: v for k, v in M.items() if k not in O or horosh(O[k])}; print('после отсева мультяшных:', len(M))
    if not M: sys.exit('ничего нет: возьми другое слово')
    M = sorted(M.values(), key=lambda m: -m['nravitsya'])[:skolko]
    from PIL import Image, ImageDraw
    w, h, n = 256, 170, 5; L = Image.new('RGB', (w * n, h * ((len(M) + n - 1) // n)), (24, 24, 24)); D = ImageDraw.Draw(L)
    for i, m in enumerate(M):
        try: k = Image.open(io.BytesIO(otkryt(m['mini']).read())).convert('RGB'); k.thumbnail((w, h - 18)); L.paste(k, (i % n * w, i // n * h + 18))
        except Exception: pass
        D.text((i % n * w + 4, i // n * h + 3), f"{i + 1}. {m['granej'] // 1000}k", fill=(255, 220, 0)); print(f"{i + 1:3}. {m['kod']}  {m['granej']:>9} граней  ♥{m['nravitsya']:<5} {m['licenziya']:<9} {m['avtor']} — {m['imya'][:60]}")
    os.makedirs(LISTY, exist_ok=True); f = os.path.join(LISTY, re.sub(r'\W+', '-', f'{slovo} {avtor or ""}'.lower()).strip('-') + '.jpg'); L.save(f, quality=90); print('лист миниатюр:', f, '\nмарки, логотипы и модели из игр и фильмов не бери')


def svedeniya(kod):
    """Свежие сведения со страницы модели. Снята с публикации — не берём."""
    try: d = spros('https://api.sketchfab.com/v3/models/' + kod); time.sleep(1)
    except urllib.error.HTTPError as e:
        if e.code == 429: raise OSError('Sketchfab просит паузу. Повтори эту модель через полчаса')
        return None
    return zapis(d, {'by': 'CC BY 4.0', 'cc0': 'CC0'}.get((d.get('license') or {}).get('slug')))


def vzyat_model(kod, proba):
    m = json.load(open(PODBOR, encoding='utf-8')).get(kod) if os.path.exists(PODBOR) else None; m = m or svedeniya(kod)
    if not m or not m['licenziya']: raise LookupError('модель снята или лицензия не подходит')
    print(f"{kod}: {m['imya']}, {m['granej']} граней, {m['licenziya']}, автор {m['avtor']}" + (f", {m['mb']} МБ — {OBJ + m['put']}" if 'put' in m else ''))
    if proba: return
    put = m.get('put') or puti().get(kod)
    if not put: raise LookupError('файла нет в Objaverse, без входа не скачать')
    f = skachat(OBJ + put, os.path.join(VESHCHI, 'objaverse', kod + '.glb')); zapisat(kod, m['imya'], m['avtor'], m['licenziya'], 'https://sketchfab.com/3d-models/' + kod, f); print('  готово:', f)


def vzyat(chto, razmer, proba):
    """Одна неудача остальных не останавливает. Возвращает то, что взять не вышло."""
    ploho = []
    for x in chto:
        try: vzyat_model(x, proba) if re.fullmatch(r'[0-9a-f]{32}', x) else poly(x, razmer, proba)
        except (LookupError, ValueError, OSError) as e: ploho.append(x); print(f'  не вышло, {x}: {e}')
    return ploho


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('delo', choices=['najti', 'vzyat', 'scena', 'vsyo']); a.add_argument('chto', nargs='*')
    a.add_argument('--razmer', default='2k', help='1k 2k 4k 8k 16k: предметы вдали 1k, рядом 4k, небо 4k, панорама фоном 16k'); a.add_argument('--skolko', type=int, default=25); a.add_argument('--stranic', type=int, default=3); a.add_argument('--avtor', help='имя автора на Sketchfab: весь парк машин в одном стиле'); a.add_argument('--proba', action='store_true'); a.add_argument('--bez-ocenok', action='store_true'); A = a.parse_args()
    if A.delo != 'vsyo' and not A.chto: sys.exit('назови, что искать или брать')
    ploho = []
    if A.delo == 'najti': najti(' '.join(A.chto), A.skolko, A.bez_ocenok, A.avtor, A.stranic)
    elif A.delo == 'vzyat': ploho = vzyat(A.chto, A.razmer, A.proba)
    elif A.delo == 'scena': [scena(x, A.proba) for x in A.chto]
    else:
        for k, v in json.load(open(SPISOK, encoding='utf-8')).items():
            if k.startswith('scena:'): scena(k[6:], A.proba)
            else: r = re.search(r'_(\d+k)\.', v['fayl']); ploho += vzyat([k], r.group(1) if r else A.razmer, A.proba)
    if ploho: sys.exit('не взято: ' + ' '.join(ploho))
