#!/bin/bash
# Pilot: planning task, arm A (memory in mind) then arm C (kernel only).
# Run in the background:  nohup bash harness/pilot_ac.sh &
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
echo "start $(date -Is)" >> logs/pilot_ac.log
python3 harness/run_arm.py --arm a --task tasks/plan-scene-map.md --max-tokens 65536 \
  > logs/a-plan-high.log 2>&1
echo "arm a done $(date -Is) exit=$?" >> logs/pilot_ac.log
python3 harness/run_arm.py --arm c --task tasks/plan-scene-map.md --max-tokens 65536 \
  > logs/c-plan-high.log 2>&1
echo "arm c done $(date -Is) exit=$?" >> logs/pilot_ac.log
