# Сетка бита: темп музыки по автокорреляции и доля склеек и вспышек, попавших в долю (±40 мс). Дописывает поле grid в JSON от ritm.py.
import sys, json, subprocess, numpy as np
mp4, js = sys.argv[1], sys.argv[2]
r = json.load(open(js, encoding='utf-8'))
SR, B = 44100, 512
a = subprocess.run(['ffmpeg','-v','error','-i',mp4,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True).stdout
x = np.frombuffer(a, np.float32); m = len(x)//B; x = x[:m*B].reshape(m,B)
t = np.arange(m)*B/SR; db = 10*np.log10((x**2).mean(1)+1e-12)
dur = t[-1]; N = int(dur*100)
env = np.full(N, np.nan)
idx = np.round(t*100).astype(int); ok = idx < N
s = np.zeros(N); c = np.zeros(N)
np.add.at(s, idx[ok], np.maximum(db[ok], -60)); np.add.at(c, idx[ok], 1)
for i in range(N): env[i] = s[i]/c[i] if c[i] else (env[i-1] if i else -60)
on = np.r_[0, np.maximum(0, np.diff(env))]
best, P = 0, 0
for lag in range(30, 101):
    v = float((on[lag:]*on[:-lag]).sum())
    if v > best: best, P = v, lag
Pb = P*2 if P < 36 else (P/2 if P > 70 else P)
bs, bp = -1, 0
for ph in range(int(Pb)):
    ii = np.round(np.arange(ph, N, Pb)).astype(int); ii = ii[ii < N-1]
    v = on[ii].sum() + on[ii+1].sum()
    if v > bs: bs, bp = v, ph
per, phase = Pb/100, bp/100
def near(ts, g): return sum(1 for q in ts if min(((q-phase)%g), g-((q-phase)%g)) <= 0.04)
cu, fl = r['cutT'], r['flashT']
g = dict(bpm=round(60/per,1), phase=phase, cutsOnBeat=f'{near(cu,per)}/{len(cu)}', cutsOnEighth=f'{near(cu,per/2)}/{len(cu)}',
         flashOnBeat=f'{near(fl,per)}/{len(fl)}', flashOnEighth=f'{near(fl,per/2)}/{len(fl)}', chanceBeat=f'{round(8/per)}%', chanceEighth=f'{round(16/per)}%')
r['grid'] = g; json.dump(r, open(js,'w',encoding='utf-8'), ensure_ascii=False); print(r['name'], g)
