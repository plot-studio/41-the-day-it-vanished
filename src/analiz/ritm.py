# Замер ритма ролика: склейки, вспышки, звуковые удары. Те же пороги, что в ritm-brauzer.js (кадр 54x96, 30 к/с; звук блоками по 512 отсчётов, полосы: вся, выше 1500 Гц, ниже 200 Гц).
import sys, subprocess, json, numpy as np
mp4, name = sys.argv[1], sys.argv[2]
W, H, FPS, SR, B = 54, 96, 30, 44100, 512
raw = subprocess.run(['ffmpeg','-v','error','-i',mp4,'-vf',f'fps={FPS},scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)/255
g = 0.2126*fr[...,0]+0.7152*fr[...,1]+0.0722*fr[...,2]
n = len(g); t = np.arange(n)/FPS
L = g.reshape(n,-1).mean(1); df = np.r_[0, np.abs(np.diff(g,axis=0)).reshape(n-1,-1).mean(1)]
def band(af):
    a = subprocess.run(['ffmpeg','-v','error','-i',mp4,'-vn','-ac','1','-ar',str(SR)] + (['-af',af] if af else []) + ['-f','f32le','-'], capture_output=True).stdout
    x = np.frombuffer(a, np.float32); m = len(x)//B; x = x[:m*B].reshape(m,B)
    return np.c_[np.arange(m)*B/SR, 10*np.log10((x**2).mean(1)+1e-12)]
A = {'full': band(None), 'hi': band('highpass=f=1500'), 'lo': band('lowpass=f=200')}
cuts, fl = [], []
for k in range(1,n):
    if df[k]>0.09 and (not cuts or t[k]-cuts[-1]>0.15): cuts.append(round(t[k],3))
    base = L[max(0,k-12):k].min()
    if L[k]-base>0.05 and (not fl or t[k]-fl[-1]>0.3): fl.append(round(t[k],3))
def ons(arr, rise=6):
    o=[]
    for k in range(4,len(arr)):
        m = arr[k-4:k,1].min()
        if arr[k,1]-m>rise and arr[k,1]>-60 and (not o or arr[k,0]-o[-1]>0.09): o.append(round(arr[k,0],3))
    return o
oH, oL, oF = ons(A['hi']), ons(A['lo']), ons(A['full'])
near = lambda ts, ev, w: sum(1 for e in ev if any(abs(x-e)<=w for x in ts))
dur = float(t[-1])
sec = []
for s in range(int(np.ceil(dur))):
    q = A['full'][(A['full'][:,0]>=s)&(A['full'][:,0]<s+1),1]
    sec.append(int(round(10*np.log10(np.mean(10**(q/10))))) if len(q) else None)
r = dict(name=name, dur=round(dur,3), medDf=round(float(np.median(df[1:])),4), stillPct=int(round(100*np.mean(df<0.004))),
         cuts=len(cuts), cutT=cuts, flashes=len(fl), flashT=fl,
         onsHi_per_s=round(len(oH)/dur,2), onsLo_per_s=round(len(oL)/dur,2), onsFull_per_s=round(len(oF)/dur,2),
         cutsWithSound=f'{near(oH+oF,cuts,0.07)}/{len(cuts)}', flashesWithSound=f'{near(oH+oF,fl,0.07)}/{len(fl)}',
         loudPerSec=sec, oLo=oL[:40], oHi=oH[:40])
print(json.dumps(r))
