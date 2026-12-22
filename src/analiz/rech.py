# Речь ролика по словам: faster-whisper large-v3-turbo на процессоре, время каждого слова.
# Запуск: python -P rech.py <папка с mp4> <папка для json> [en|ru|auto]
# Звук вынимаем через ffmpeg: встроенное чтение звука faster-whisper несовместимо с установленной версией av.
import sys, json, os, glob, time, subprocess
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
from faster_whisper import WhisperModel
vid_dir, out_dir = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else "en"
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=8)
for f in sorted(glob.glob(os.path.join(vid_dir, "*.mp4"))):
    vid = os.path.splitext(os.path.basename(f))[0]
    out = os.path.join(out_dir, vid + ".json")
    if os.path.exists(out): continue
    t0 = time.time()
    pcm = subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
    audio = np.frombuffer(pcm, np.float32).copy()
    segs, info = m.transcribe(audio, language=None if lang == "auto" else lang, word_timestamps=True, vad_filter=False, beam_size=5)
    data = []
    for s in segs:
        data.append(dict(start=s.start, end=s.end, text=s.text, words=[dict(w=w.word, s=w.start, e=w.end, p=w.probability) for w in (s.words or [])]))
    json.dump(dict(id=vid, lang=info.language, dur=info.duration, segs=data), open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(vid, round(time.time() - t0, 1), "s", flush=True)
print("DONE")
