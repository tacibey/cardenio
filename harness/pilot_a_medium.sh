#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
echo "start $(date -Is)" >> logs/pilot_a.log
python3 harness/run_arm.py --arm a --task tasks/plan-scene-map.md --effort medium --max-tokens 32768 --timeout 7200 \
  > logs/a-plan-medium.log 2>&1
echo "arm a (medium) done $(date -Is) exit=$?" >> logs/pilot_a.log
