#!/bin/bash
# file de rendu : attend la fin du rendu en cours (PID $1), puis prend les tâches de jobs.txt une par une
cd /work/burtos/b3d; while kill -0 $1 2>/dev/null; do sleep 4; done; idle=0
while true; do
  L=$(flock jobs.lock bash -c 'head -1 jobs.txt; sed -i 1d jobs.txt'); if [ -z "$L" ]; then idle=$((idle+1)); [ $idle -gt 500 ] && break; sleep 5; continue; fi
  [ "$L" = STOP ] && { echo STOP >> jobs.txt; break; }; idle=0; set -- $L; mkdir -p out/P$1
  echo "$(date +%T) debut $L" >> jobs.log; ../blender/b53/blender -b --python scene$1.py -- $1 720 1280 12 out/P$1 $2 2 > out/P$1/l_${2/:/_}.txt 2>&1; echo "$(date +%T) fin $L ($(ls out/P$1/*.exr | wc -l) images)" >> jobs.log
done
