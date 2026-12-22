#!/bin/sh
# Run from Terminal on a Mac with Metal and the Xcode command-line tools.
set -eu
cd "$(dirname "$0")"
sh src/build.sh
case "${1:-full}" in
    preview)
        python3 src/render.py move_preview 360 6 0:720:1
        ;;
    full)
        python3 src/render.py master 1080 24 0:720:1
        work/score > work/score.f32
        python3 src/finish.py
        python3 src/verify.py
        ;;
    *) echo 'Use sh render.sh [preview|full]' >&2; exit 1 ;;
esac
