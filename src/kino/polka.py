"""Полка: готовые модели, материалы, небо и целые сцены вместо простых фигур. Вход и оплата не нужны.

    python src/kino/polka.py najti violin                  лист миниатюр и список: выбери глазами
    python src/kino/polka.py vzyat <код с листа>           скачать модель
    python src/kino/polka.py vzyat fire_hydrant asphalt_02 pump_station --razmer 2k      то же из Poly Haven по имени
    python src/kino/polka.py scena hidden_alley            готовая сцена Poly Haven целиком
    python src/kino/polka.py chelovek Male_Adult_01 Pilot_Male_01 m_walk_neutral_01      люди со скелетом и записи шага
    python src/kino/polka.py snimki --mesto perehod                                      настоящие снимки места, только для сравнения: отобраны командой
    python src/kino/polka.py snimki "flooded tunnel" --mesto metro                       добавить свои: слова или подборка "Category:…"
    python src/kino/polka.py adres <ссылка> --avtor NASA --licenziya "public domain"     любой файл по прямой ссылке; архив распакуется
    python src/kino/polka.py vsyo                          собрать полку заново на другом устройстве

Ключ --proba показывает адреса и размеры и ничего не скачивает.
Модели из таблицы docs/brief/mir.md записаны в src/kino/podbor.json: автор, лицензия и путь известны, сайт Sketchfab для них не нужен.
Скачанное лежит в materials/_large/assets/, список — в src/kino/polka.json, автор и лицензия сами попадают в docs/research/CREDITS.md.
Слова для поиска — любые английские: "cooling tower", cockpit, "subway station". Не нашлось — смени слово, а не лепи.
"""
import argparse, gzip, hashlib, html, io, json, os, re, shutil, sys, time, urllib.error, urllib.parse, urllib.request

for p in (sys.stdout, sys.stderr): p.reconfigure(encoding='utf-8', line_buffering=True)
KOREN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VESHCHI, KESH, LISTY = (os.path.join(KOREN, 'materials', '_large', x) for x in ('assets', 'cache', 'polka'))
SPISOK, PODBOR, SNIMKI, AVTORY = (os.path.join(KOREN, *x.split('/')) for x in ('src/kino/polka.json', 'src/kino/podbor.json', 'src/kino/snimki.json', 'docs/research/CREDITS.md'))
OBJ, OCENKI = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/', 'https://huggingface.co/datasets/cindyxl/ObjaversePlusPlus/resolve/main/annotated_800k.json'
LYUDI, SKLAD = 'https://api.github.com/repos/microsoft/Microsoft-Rocketbox/contents/Assets/', 'https://commons.wikimedia.org/w/api.php?'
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


def raspakovat(arhiv, papka):
    """Архив после распаковки удаляется: иначе каждая сцена занимает двойное место."""
    shutil.rmtree(papka + '.part', ignore_errors=True); shutil.unpack_archive(arhiv, papka + '.part'); os.replace(papka + '.part', papka); os.remove(arhiv); return papka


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
    u = f'https://dl.polyhaven.org/file/ph-assets/Scenes/{imya}.zip'; papka = os.path.join(VESHCHI, 'sceny', imya); print(imya, SCENY[imya], u)
    if proba: return
    if not os.path.isdir(papka): raspakovat(skachat(u, papka + '.zip'), papka)
    zapisat('scena:' + imya, 'сцена ' + imya, 'Poly Haven', 'CC0', 'https://polyhaven.com/collections/' + imya, papka); print('  готово:', papka)


# ---------- люди Microsoft Rocketbox: лицензия MIT ----------
def chelovek(imya, proba):
    """Человек со скелетом (Male_Adult_01, Pilot_Male_01) или запись движения (m_walk_neutral_01). Имена — docs/brief/lyudi.md."""
    if re.match(r'[fm]_', imya): fayly = [x for x in spros(LYUDI + 'Animations/all_animations_max_motextr_xy') if x['name'].split('.')[0] == imya]; papka = 'dvizheniya'
    else: papka = imya; fayly = [x for p in ('Export', 'Textures') for x in spros(f"{LYUDI}Avatars/{'Adults' if '_Adult_' in imya else 'Professions'}/{imya}/{p}") if x['type'] == 'file']
    if not fayly: raise LookupError('такого имени нет')
    papka = os.path.join(VESHCHI, 'rocketbox', papka); print(f"{imya}: файлов {len(fayly)}, {sum(x['size'] for x in fayly) / 1e6:.1f} МБ — {fayly[0]['download_url']}")
    if proba: return
    for x in fayly: skachat(x['download_url'], os.path.join(papka, x['path'].split('/')[-2], x['name']), x['size'])
    zapisat('lyudi:' + imya, 'люди и движения Rocketbox', 'Microsoft', 'MIT', 'https://github.com/microsoft/Microsoft-Rocketbox', os.path.join(papka, fayly[0]['path'].split('/')[-2], fayly[0]['name'])); print('  готово:', papka)


# ---------- любая прямая ссылка ----------
def adres(url, avtor, licenziya, stranica, proba):
    """Дома Манхэттена, карты NASA, материалы ambientCG. Источник и лицензию назови сам: без них файл не берём."""
    imya = re.sub(r'[^\w.-]+', '-', urllib.parse.unquote(os.path.basename(urllib.parse.urlsplit(url).path))) or 'fayl'; put = os.path.join(VESHCHI, 'adresa', imya); arhiv = imya.lower().endswith('.zip')
    print(f"{imya}: {int(otkryt(url).headers.get('Content-Length') or 0) / 1e6:.1f} МБ — {url}")
    if proba: return
    if not avtor or not licenziya: raise ValueError('назови источник и лицензию: --avtor, --licenziya')
    if arhiv: put = put[:-4]
    if not os.path.exists(put): raspakovat(skachat(url, put + '.zip'), put) if arhiv else skachat(url, put)
    zapisat('adres:' + url, imya, avtor, licenziya, stranica or url, put); print('  готово:', put)


# ---------- настоящие снимки мест: только для сравнения, в ролик не идут ----------
def snimki(slova, mesto, skolko, proba):
    """Фотографии с Викисклада в materials/_large/etalony/<место>/: с ними кадр сверяют proverka_kadra.py и критик.
    slova — слова для поиска, подборка сайта "Category:Manhattanhenge" или номера файлов. Без слов — снимки места, которые отобрала команда: snimki.json."""
    def vopros(**q):
        for raz in range(3):
            d = spros(SKLAD + urllib.parse.urlencode(dict(q, action='query', format='json')))
            if 'error' not in d: return d.get('query', {})
            print('  Викисклад занят, жду'); time.sleep(5 + 15 * raz)
        raise OSError('Викисклад занят. Повтори через десять минут или возьми готовую подборку Category:…')
    if not slova:
        svoi = json.load(open(SNIMKI, encoding='utf-8')).get(mesto)
        if not svoi: raise LookupError('для этого места команда снимков не отбирала: слова — docs/brief/mir.md, раздел 0')
        slova = '|'.join(map(str, svoi)); skolko = 50
    if slova.startswith('Category:'):                                                                   # подборка большая и стоит по алфавиту: берём не первые, а вразброс
        v = [x['pageid'] for x in vopros(list='categorymembers', cmtitle=slova, cmtype='file', cmlimit=500).get('categorymembers', [])]; q = dict(pageids='|'.join(str(v[i * len(v) // min(len(v), 40)]) for i in range(min(len(v), 40)))) if v else None
    else: q = dict(pageids=slova) if re.fullmatch(r'[\d|]+', slova) else dict(generator='search', gsrsearch=slova + ' filetype:bitmap', gsrnamespace=6, gsrlimit=50)
    d = {'query': vopros(prop='imageinfo', iiprop='url|size|mime|extmetadata', iiurlwidth=1280, **q)} if q else {}
    v = [(str(p['pageid']), p['title'][5:], p['imageinfo'][0]) for p in sorted(d.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0)) if p.get('imageinfo')]
    v = [x for x in v if x[2]['mime'] == 'image/jpeg' and min(x[2]['width'], x[2]['height']) >= 1000][:skolko]; papka = os.path.join(KOREN, 'materials', '_large', 'etalony', mesto or re.sub(r'\W+', '-', slova.lower()).strip('-'))
    if not v: raise LookupError('снимков нет: возьми другие слова, по-английски')
    print(f'{slova[:60]}: снимков {len(v)} → {papka}')
    for kod, imya, i in v:
        m = {k: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html.unescape((i.get('extmetadata', {}).get(k) or {}).get('value') or ''))).strip()[:80] for k in ('Artist', 'LicenseShortName')}; print(f"  {kod}  {i['width']}×{i['height']}  {m['LicenseShortName']:<14} {imya[:80]}")
        if proba: continue
        skachat(i['thumburl'], os.path.join(papka, kod + '.jpg')); time.sleep(1)
        with open(os.path.join(papka, 'istochniki.txt'), 'a', encoding='utf-8') as f: f.write(f"{kod}.jpg — {imya} — {m['Artist']} — {m['LicenseShortName']} — {i['descriptionurl']}\n")
    if not proba: print('открой и выброси лишнее: рисунки, другое время суток, людей крупным планом')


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


def po_odnomu(chto, kak):
    """Одна неудача остальных не останавливает. Возвращает то, что взять не вышло."""
    ploho = []
    for x in chto:
        try: kak(x)
        except (LookupError, ValueError, OSError) as e: ploho.append(x); print(f'  не вышло, {x}: {e}')
    return ploho


def vzyat(chto, razmer, proba): return po_odnomu(chto, lambda x: vzyat_model(x, proba) if re.fullmatch(r'[0-9a-f]{32}', x) else poly(x, razmer, proba))


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('delo', choices=['najti', 'vzyat', 'scena', 'chelovek', 'snimki', 'adres', 'vsyo']); a.add_argument('chto', nargs='*')
    a.add_argument('--mesto', help='папка для снимков: perehod, stanciya'); a.add_argument('--licenziya'); a.add_argument('--stranica', help='страница, где указана лицензия')
    a.add_argument('--razmer', default='2k', help='1k 2k 4k 8k 16k: предметы вдали 1k, рядом 4k, небо 4k, панорама фоном 16k'); a.add_argument('--skolko', type=int, default=25); a.add_argument('--stranic', type=int, default=3); a.add_argument('--avtor', help='поиск: имя автора на Sketchfab, весь парк машин в одном стиле; ссылка: чьё это'); a.add_argument('--proba', action='store_true'); a.add_argument('--bez-ocenok', action='store_true'); A = a.parse_args()
    if A.delo != 'vsyo' and not (A.delo == 'snimki' and A.mesto) and not A.chto: sys.exit('назови, что искать или брать')
    ploho = []
    if A.delo == 'najti': najti(' '.join(A.chto), A.skolko, A.bez_ocenok, A.avtor, A.stranic)
    elif A.delo == 'vzyat': ploho = vzyat(A.chto, A.razmer, A.proba)
    elif A.delo == 'scena': ploho = po_odnomu(A.chto, lambda x: scena(x, A.proba))
    elif A.delo == 'chelovek': ploho = po_odnomu(A.chto, lambda x: chelovek(x, A.proba))
    elif A.delo == 'snimki': ploho = po_odnomu(A.chto or [''], lambda x: snimki(x, A.mesto, min(A.skolko, 12), A.proba))
    elif A.delo == 'adres': ploho = po_odnomu(A.chto, lambda x: adres(x, A.avtor, A.licenziya, A.stranica, A.proba))
    else:
        for k, v in json.load(open(SPISOK, encoding='utf-8')).items():
            vid, _, x = k.partition(':')
            if vid == 'scena': ploho += po_odnomu([x], lambda x: scena(x, A.proba))
            elif vid == 'lyudi': ploho += po_odnomu([x], lambda x: chelovek(x, A.proba))
            elif vid == 'adres': ploho += po_odnomu([x], lambda x: adres(x, v['avtor'], v['licenziya'], v['stranica'], A.proba))
            else: r = re.search(r'_(\d+k)\.', v['fayl']); ploho += vzyat([k], r.group(1) if r else A.razmer, A.proba)
    if ploho: sys.exit('не взято: ' + ' '.join(ploho))
