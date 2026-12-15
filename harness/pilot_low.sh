#!/bin/bash
# The matched low-effort comparison: A, then B, then C, on the lean plan task.
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
for arm in a b c; do
  echo "$arm start $(date -Is)" >> logs/pilot_low.log
  if [ "$arm" = "b" ]; then
    python3 harness/run_arm.py --arm b --task tasks/plan-scene-map-lean.md --rounds 4 \
      --effort low --max-tokens 8192 --timeout 7200 > "logs/${arm}-plan-low.log" 2>&1
  else
    python3 harness/run_arm.py --arm "$arm" --task tasks/plan-scene-map-lean.md \
      --effort low --max-tokens 8192 --timeout 7200 > "logs/${arm}-plan-low.log" 2>&1
  fi
  echo "$arm done $(date -Is) exit=$?" >> logs/pilot_low.log
done
