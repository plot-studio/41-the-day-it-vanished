#!/bin/bash
# Все кадры: bash vse.sh <папка> <качество 0.5|1>
R="$1"; Q="$2"; B=/c/Moksem/blender.exe; cd "$(dirname "$0")"; N="$R\\nebo.png"
run(){ $B -b --factory-startup -P $1 -- $2 "$R\\$3.png" $Q "$N" 2>&1 | grep -i "error:\|Trace\|line [0-9]"; echo "$3 $(date +%T)"; }
[ -f "$N" ] || python nebo.py "$N" 3840 2160 60 5
for k in ${3:-a_volna a_noch a_starik a_zapravka b_volna b_noch b_starik b_zapravka c_volna c_noch c_starik c_zapravka a_final}; do
 case $k in
  a_volna) run gorod.py volna $k;; a_noch) run gorod.py noch $k;; a_final) run gorod.py final $k;; a_starik) run komnata.py maket $k;; a_zapravka) run zapravka.py maket $k;;
  b_volna) run gorod_kino.py volna $k;; b_noch) run gorod_kino.py noch $k;; b_starik) run komnata.py kino $k;; b_zapravka) run zapravka.py kino $k;;
  c_*) run bumaga.py ${k#c_} $k;;
 esac
done
