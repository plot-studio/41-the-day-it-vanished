# Текст ролика по расшифровке: слова в секунду, длина первой фразы, длина предложений, цифры, вопросы.
# Хвост-галлюцинацию на музыке после рассказа отрезает (низкая уверенность или повтор во второй половине ролика).
# Запуск: python -P tekst.py <папка asr> <meta.json>  → speech_clean.json рядом с папкой asr
import sys, json, glob, os, re, statistics as st
sys.stdout.reconfigure(encoding="utf-8")
d = sys.argv[1]; meta = {r['id']: r for r in json.load(open(sys.argv[2], encoding='utf-8'))}
NUMW = set('one two three four five six seven eight nine ten eleven twelve fifteen twenty thirty forty fifty hundred thousand million millions billion dozen'.split())
out = []
for f in glob.glob(os.path.join(d, '*.json')):
    j = json.load(open(f, encoding='utf-8')); vid = j['id']; m = meta[vid]
    segs = j['segs']
    # обрезаем хвост-галлюцинацию: сегменты с низкой уверенностью или повтором
    keep = []
    for s in segs:
        ws = s['words']
        if not ws: continue
        pr = st.mean(w['p'] for w in ws)
        txt = s['text'].lower()
        rep = re.search(r'(\b\w+\b(?:\s+\w+){0,3})(?:\W+\1){3,}', txt)
        if (pr < 0.55 or rep) and s['start'] > 0.6 * (m['dur'] or 100): break
        keep.append(s)
    W = [w for s in keep for w in s['words']]
    text = ''.join(w['w'] for w in W).strip()
    sents = [x.strip() for x in re.split(r'(?<=[.!?])\s+', text) if x.strip()]
    sl = [len(x.split()) for x in sents]
    t0, t1 = W[0]['s'], W[-1]['e']
    nums = sum(1 for w in W if re.search(r'\d', w['w']) or w['w'].strip(' ,.!?').lower() in NUMW)
    q = sum(1 for x in sents if x.endswith('?'))
    out.append(dict(id=vid, views=m['views'], date=m['date'], dur=m['dur'], words=len(W), speech_end=round(t1, 2), tail=round(m['dur'] - t1, 2),
                    wps=round(len(W) / (t1 - t0), 2), sents=len(sents), sent_len=round(st.mean(sl), 1), short_sents=round(sum(1 for x in sl if x <= 5) / len(sl), 2),
                    nums=nums, questions=q, hook_words=sl[0], hook_end=None, last=sents[-1], text=text))
    # конец первого предложения
    acc = 0
    for w in W:
        if re.search(r'[.!?]$', w['w'].strip()): out[-1]['hook_end'] = round(w['e'], 2); break
out.sort(key=lambda r: -r['views'])
json.dump(out, open(os.path.join(d, '..', 'speech_clean.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('id views date dur words wps sents sentlen short% nums q hookW hookEnd tail | last')
for r in out:
    print(r['id'], f"{r['views']/1e6:.2f}", r['date'][4:], r['dur'], r['words'], r['wps'], r['sents'], r['sent_len'], r['short_sents'], r['nums'], r['questions'], r['hook_words'], r['hook_end'], r['tail'], '|', r['last'][:90])
