# Установка голоса Qwen3-TTS (Apache-2.0) в отдельное окружение проекта.
# Окружение и веса ложатся в materials\_large\tts\ — эта папка не попадает в git.
# Проверка безопасности: docs\audit\2026-12-09-golos-voicestudio-qwen3-tts-proverka.md
# Запуск:  powershell -ExecutionPolicy Bypass -File <путь>\src\golos\ustanovka.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Root
$env:HF_HUB_DISABLE_TELEMETRY = "1"
$Venv = "materials\_large\tts\venv"
$Py = "$Venv\Scripts\python.exe"

function Invoke-Step($Title, [scriptblock]$Action) {
    Write-Host ""
    Write-Host "== $Title" -ForegroundColor Cyan
    & $Action
    if ($LASTEXITCODE -ne 0) { throw "Шаг не удался: $Title (код $LASTEXITCODE)" }
}

if (-not (Test-Path $Py)) {
    Invoke-Step "Окружение Python 3.12" { py -3.12 -m venv $Venv }
}
Invoke-Step "Обновление pip" { & $Py -m pip install --upgrade pip }
Invoke-Step "PyTorch для процессора (около 200 МБ)" { & $Py -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu }
Invoke-Step "Зависимости модели, без демо-оболочки gradio" { & $Py -m pip install "transformers==4.57.3" "accelerate==1.12.0" librosa soundfile sox onnxruntime einops }
Invoke-Step "Пакет qwen-tts 0.1.1 без лишних зависимостей" { & $Py -m pip install --no-deps "qwen-tts==0.1.1" }
Invoke-Step "Веса модели VoiceDesign 1.7B (4,5 ГБ)" { & $Py -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', local_dir='materials/_large/tts/Qwen3-TTS-12Hz-1.7B-VoiceDesign')" }
Invoke-Step "Проверка" { & $Py -c "import torch, qwen_tts; print('Голос установлен, torch', torch.__version__)" }

Write-Host ""
Write-Host "Готово. Можно возвращаться к Claude." -ForegroundColor Green
