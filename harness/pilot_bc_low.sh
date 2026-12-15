#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
echo "b start $(date -Is)" >> logs/pilot_low.log
python3 harness/run_arm.py --arm b --task tasks/plan-scene-map-lean.md --rounds 4 --effort low --max-tokens 16384 --timeout 7200 > logs/b-plan-low.log 2>&1
echo "b done $(date -Is) exit=$?" >> logs/pilot_low.log
echo "c start $(date -Is)" >> logs/pilot_low.log
python3 harness/run_arm.py --arm c --task tasks/plan-scene-map-lean.md --effort low --max-tokens 16384 --timeout 3600 > logs/c-plan-low.log 2>&1
echo "c done $(date -Is) exit=$?" >> logs/pilot_low.log
