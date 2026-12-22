#!/bin/sh
set -eu
mkdir -p build
clang++ -O3 -ffast-math -std=c++17 -fobjc-arc src/render.mm -framework Foundation -framework CoreGraphics -framework CoreText -framework Metal -o build/render
clang++ -O3 -std=c++17 src/sound.cpp -o build/sound
