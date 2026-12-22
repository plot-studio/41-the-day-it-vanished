"""Озвучка ролика моделью Qwen3-TTS VoiceDesign (Apache-2.0), на процессоре.

Запуск из корня проекта окружением голоса:
  materials\\_large\\tts\\venv\\Scripts\\python.exe -P src\\golos\\ozvuchka.py proby
  materials\\_large\\tts\\venv\\Scripts\\python.exe -P src\\golos\\ozvuchka.py tekst <голос> <зерно> [дубль]

proby — по одной пробе каждого голоса на трёх первых фразах;
tekst — весь текст одним проходом выбранным голосом (один проход = один тембр).
Файлы ложатся в materials\\_large\\tts\\proby и materials\\_large\\tts\\golos.
"""
import json
import os
import sys
import time

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import numpy as np
import soundfile as sf
import torch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TTS = os.path.join(ROOT, "materials", "_large", "tts")
MODEL = os.path.join(TTS, "Qwen3-TTS-12Hz-1.7B-VoiceDesign")
MODEL_BASE = os.path.join(TTS, "Qwen3-TTS-12Hz-1.7B-Base")      # клон голоса по образцу

# Текст для голоса: числа словами. Источник — docs/plans/2026-12-09-alsib-plan.md §3.
FRAZY = [
    "Рыбак видит на дне озера под Мурманском американский истребитель.",
    "На борту — красная звезда. Чтобы попасть сюда, он прошёл полмира.",
    "Это «Аэрокобра». Её собрали в ноябре сорок третьего под Ниагарой.",
    "Девятнадцатилетняя работница пишет внутри карандашом своё имя.",
    "Фронту нужны самолёты, но морем опасно: один конвой унёс на дно двести десять машин.",
    "Поэтому её гонят своим ходом — через Канаду на Аляску.",
    "В Фэрбенксе её принимают советские лётчики. Впереди — шесть с половиной тысяч километров.",
    "Чукотка, Якутия, зима. Как пройти, если нет ни дорог, ни ориентиров?",
    "Летят стаей: впереди бомбардировщик со штурманом, за ним — истребители.",
    "За бортом минус пятьдесят. Масло густое, как патока. На ночь моторы греют печками под брезентом.",
    "Анадырь. Марково. Сеймчан. Якутск. Киренск. Красноярск.",
    "Дальше — фронт: Карелия, Заполярье, бортовой номер двадцать три.",
    "Ноябрь сорок четвёртого. У двадцатидвухлетнего лейтенанта Ивана Барановского — в моторе рвутся шатуны.",
    "Он сажает самолёт на замёрзшее озеро. Самолёт уходит под лёд.",
    "Шестьдесят лет он лежит на дне. В две тысячи четвёртом его поднимают — вместе с лётчиком.",
    "А внутри находят ту самую подпись карандашом.",
    "Из двух с половиной тысяч «Аэрокобр» этой трассы домой вернулась только она.",
    "Сегодня она стоит в полумиле от цеха, где её собрали.",
]

GOLOSA = {
    # диктор документального кино о войне
    "diktor": "A deep, mature male baritone, about fifty years old, narrating a documentary about the Second World War. "
              "Calm, grave and restrained, every word carries weight. Clear, precise diction, an unhurried measured pace, "
              "a warm low timbre with a slight huskiness. No theatrical pathos.",
    # в духе фронтовой кинохроники, но не подражание конкретному человеку
    "khronika": "A low, resonant male voice of a wartime newsreel announcer. Firm, solemn and dignified, a strong chest voice, "
                "very precise articulation, a steady rhythm, serious and confident. Speaks slowly and clearly.",
    # рассказчик правдивой истории
    "rasskazchik": "A middle-aged man with a low, slightly raspy voice telling a true war story. Quiet intensity, restrained emotion, "
                   "deliberate pauses between sentences, a slow and steady pace, close and intimate, like a voice-over in a film.",
}


def load(path=MODEL):
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(6)
    t = time.time()
    m = Qwen3TTSModel.from_pretrained(path, device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
    print(f"модель загружена за {time.time() - t:.0f} с", flush=True)
    return m


def say(m, text, golos, seed):
    torch.manual_seed(seed)
    np.random.seed(seed)
    t = time.time()
    wavs, sr = m.generate_voice_design(text=text, language="Russian", instruct=GOLOSA[golos])
    w = wavs[0]
    print(f"  {golos} зерно {seed}: {len(w) / sr:.1f} с звука за {time.time() - t:.0f} с", flush=True)
    return w, sr


def main():
    mode = sys.argv[1]
    if mode == "klon":
        # klon <образец.wav> <зерно> [номера фраз через запятую]
        # Голос, придуманный описанием (проба), становится образцом: базовая модель читает каждую фразу его голосом.
        ref, seed = sys.argv[2], int(sys.argv[3])
        only = {int(x) for x in sys.argv[4].split(",")} if len(sys.argv) > 4 else None
        ref_text = json.load(open(os.path.join(os.path.dirname(ref), "proby.json"), encoding="utf-8"))["text"]             if os.path.exists(os.path.join(os.path.dirname(ref), "proby.json")) else " ".join(FRAZY[:3])
        m = load(MODEL_BASE)
        prompt = m.create_voice_clone_prompt(ref_audio=ref, ref_text=ref_text)
        out = os.path.join(TTS, "golos", f"klon-{seed}")
        os.makedirs(out, exist_ok=True)
        for i, ph in enumerate(FRAZY, 1):
            if only and i not in only:
                continue
            torch.manual_seed(seed * 100 + i)
            np.random.seed(seed * 100 + i)
            t = time.time()
            wavs, sr = m.generate_voice_clone(text=ph, language="Russian", voice_clone_prompt=prompt)
            sf.write(os.path.join(out, f"{i:02d}.wav"), wavs[0], sr)
            print(f"  фраза {i}: {len(wavs[0]) / sr:.1f} с за {time.time() - t:.0f} с", flush=True)
        json.dump(dict(ref=os.path.relpath(ref, ROOT), ref_text=ref_text, seed=seed, frazy=FRAZY),
                  open(os.path.join(out, "klon.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return
    m = load()
    if mode == "proby":
        out = os.path.join(TTS, "proby")
        os.makedirs(out, exist_ok=True)
        text = " ".join(FRAZY[:3])
        jobs = [(g, s) for s in (11, 23) for g in GOLOSA]
        for g, s in jobs:
            fn = os.path.join(out, f"{g}-{s}.wav")
            if os.path.exists(fn):
                continue
            w, sr = say(m, text, g, s)
            sf.write(fn, w, sr)
        json.dump(dict(text=text, golosa=GOLOSA), open(os.path.join(out, "proby.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    elif mode == "tekst":
        g, s = sys.argv[2], int(sys.argv[3])
        dubl = sys.argv[4] if len(sys.argv) > 4 else "1"
        out = os.path.join(TTS, "golos")
        os.makedirs(out, exist_ok=True)
        text = "\n".join(FRAZY)
        w, sr = say(m, text, g, s)
        fn = os.path.join(out, f"{g}-{s}-d{dubl}.wav")
        sf.write(fn, w, sr)
        json.dump(dict(text=text, golos=g, instruct=GOLOSA[g], seed=s), open(fn[:-4] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(fn)


if __name__ == "__main__":
    main()
