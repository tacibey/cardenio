#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
echo "start $(date -Is)" >> logs/probe_a.log
python3 harness/run_arm.py --arm a --task tasks/_probe.md --effort low --max-tokens 512 --timeout 7200 \
  > logs/a-probe.log 2>&1
echo "done $(date -Is) exit=$?" >> logs/probe_a.log
