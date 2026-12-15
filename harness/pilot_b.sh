#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
echo "start $(date -Is)" >> logs/pilot_b.log
python3 harness/run_arm.py --arm b --task tasks/plan-scene-map.md --rounds 4 --max-tokens 16384 \
  > logs/b-plan-high.log 2>&1
echo "arm b done $(date -Is) exit=$?" >> logs/pilot_b.log
