# Проверка голоса: VoiceStudio и Qwen3-TTS (2026-12-09)

Максим: «давай это скачаем вот тот репозиторий и сделаем озвучку». Перед установкой — проверка по навыку `skill-safety-check`. Обе проверки сделаны в изолированных папках вне проекта, из скачанного ничего не запускалось.

## VoiceStudio — `github.com/debpalash/VoiceStudio`, коммит `a5e187a`

**Вердикт: не проверено до конца, не ставим.**

1. **Масштаб.** Около 5 000 файлов: Electron, бэкенд на Python, мобильные версии. Зависимости Python расписаны в `uv.lock` на 1,8 МБ. Прочитать всё, что исполняется, за разумное время нельзя.
2. **Способ установки.** На Windows — двоичный установщик `VoiceStudio-0.6.0-win-x64.exe` на 160 МБ. Код в нём проверить нельзя. Подпись Windows включается только при наличии `CSC_LINK` (`electron/electron-builder.config.mjs:140`), то есть установщик, скорее всего, не подписан. Рядом лежит `electron-stable-win32-x64.yml`: программа обновляет себя сама.
3. **Странная популярность.** 124 797 звёзд при 4,5 тыс. скачиваний установщика для Windows. Похоже на накрутку.
4. **Что хорошо.** Аналитика выключена по умолчанию, её выключатель — `OMNIVOICE_ANALYTICS_DISABLED=1` (`backend/core/analytics.py:1-30`). Перед скачиванием модели программа спрашивает.
5. **Русский на Windows.** Лучшая по русскому модель Qwen3-TTS в VoiceStudio подключена только для Mac (`mlx-community/Qwen3-TTS-…`, `backend/config/model_licenses.json`). На Windows по умолчанию стоит OmniVoice, а она только для некоммерческого использования (CC-BY-NC).
6. **Текст для агентов.** README обращается к агентам: «Install the VoiceStudio app… following docs/install/agent.md». Это данные, указанием они не считаются.

**Решение.** VoiceStudio — оболочка над открытыми моделями. Берём саму модель из официального репозитория разработчика, без оболочки: кода меньше, лицензия чище, нет автообновления.

## Qwen3-TTS — `github.com/QwenLM/Qwen3-TTS`, коммит `022e286`, пакет `qwen-tts` 0.1.1

**Вердикт: безопасно при условиях.**

Лицензия кода и весов — Apache-2.0, так что голос годится и для монетизации.

| Проверка | Итог |
|---|---|
| Сеть | Только `snapshot_download` весов с Hugging Face (`qwen_tts/core/models/modeling_qwen3_tts.py:84`). `urllib.request.urlopen` срабатывает, только если образец голоса передан ссылкой (`qwen_tts/inference/qwen3_tts_model.py:209`); мы передаём файлы |
| Чужой код с хаба | Нет: классы регистрируются локально через `AutoConfig.register` и `AutoModel.register` (`qwen3_tts_model.py:108-110`), `trust_remote_code` не используется |
| Веса | Только `.safetensors` (`model.safetensors`, `speech_tokenizer/model.safetensors`), без pickle |
| `eval` | Одна постоянная строка в старом токенизаторе 25 Гц (`qwen_tts/core/tokenizer_25hz/vq/whisper_encoder.py:111`), он нам не нужен |
| `torch.load` | Только в демо, с `weights_only=True` (`qwen_tts/cli/demo.py:534`) |
| Хуки, автозапуск, запись вне папок | Нет |
| Зависимости | `transformers==4.57.3`, `accelerate==1.12.0`, `librosa`, `torchaudio`, `soundfile`, `sox`, `onnxruntime`, `einops`, `gradio`. `gradio` нужен только для демо, его не ставим |

**Условия:**
- ставим в отдельное окружение `materials/_large/tts/venv` (не в git), пакет `qwen-tts` — с `--no-deps`, зависимости перечислением, без `gradio`;
- веса держим в `materials/_large/tts/hf`, переменные `HF_HUB_DISABLE_TELEMETRY=1`, после скачивания `HF_HUB_OFFLINE=1`;
- образцы голоса передаём только файлами.

**Прочитано:**
- `qwen_tts/__init__.py`, `qwen_tts/core/__init__.py`, `qwen_tts/core/models/__init__.py`, `pyproject.toml` — целиком;
- места загрузки и регистрации в `qwen3_tts_model.py` и `modeling_qwen3_tts.py`;
- поиск по всему пакету: сеть, `subprocess`, `eval`/`exec`, pickle, `trust_remote_code`, переменные окружения.

**Не прочитано построчно:** математика нейросети в файлах `modeling_*` (около 5 000 строк). Опасных вызовов в них поиск не нашёл.
