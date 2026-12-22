#!/bin/sh
set -eu
mkdir -p work/cache output
clang++ -O3 -std=c++17 -fobjc-arc -framework Foundation -framework Metal -fmodules-cache-path=work/cache src/orbit.mm -o work/orbit
clang++ -O3 -std=c++17 src/score.cpp -o work/score
