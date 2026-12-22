# Звук ролика: громкость голоса и подложки под ним (по паузам между словами из расшифровки), хвост после последнего слова.
# Запуск: python -P zvuk.py <папка канала с vid/ и asr/>  → audio_bed.json
# Общую громкость в LUFS мерим отдельно: ffmpeg -i ролик.mp4 -af ebur128 -f null -
import json, subprocess, numpy as np, glob, os, sys
sys.stdout.reconfigure(encoding='utf-8')
Z = sys.argv[1]; SR = 16000; res = {}
for f in sorted(glob.glob(os.path.join(Z, 'asr', '*.json'))):
    j = json.load(open(f, encoding='utf-8')); vid = j['id']
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(Z, 'vid', vid + '.mp4'), '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(pcm, np.float32)
    W = [w for s in j['segs'] for w in s['words']]
    def db(a, b):
        seg = x[int(a * SR):int(b * SR)]
        return 10 * np.log10((seg ** 2).mean() + 1e-12) if len(seg) > 160 else None
    sp = [v for v in (db(w['s'], w['e']) for w in W if w['e'] - w['s'] > 0.12) if v is not None]
    gaps = [v for v in (db(W[i - 1]['e'] + 0.05, W[i]['s'] - 0.05) for i in range(1, len(W)) if W[i]['s'] - W[i - 1]['e'] > 0.35) if v is not None]
    res[vid] = dict(speech=round(float(np.median(sp)), 1), gap=round(float(np.median(gaps)), 1) if gaps else None, ngaps=len(gaps))
    print(vid, res[vid])
json.dump(res, open(os.path.join(Z, 'audio_bed.json'), 'w'), indent=1)
