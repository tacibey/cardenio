#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
python3 harness/write_scenes.py --map plans/final-map.md --arm b --scenes 1-10 --rounds 3 \
  --effort low --max-tokens 16384 --timeout 1800 > logs/b-write.log 2>&1 &
python3 harness/write_scenes.py --map plans/final-map.md --arm c --scenes 1-10 \
  --effort low --max-tokens 16384 --timeout 1800 > logs/c-write.log 2>&1 &
wait
echo "bc done $(date -Is)" >> logs/bc-write.log
