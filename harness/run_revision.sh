#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
python3 harness/revise_scenes.py --arm a --scenes all --effort low --max-tokens 16384 --timeout 1800 \
  --note "This scene is the one where the verse most needs to breathe: cut any line that only sounds old, and let the sense carry the line past its end." \
  > logs/a-revision.log 2>&1
echo "revision done $(date -Is)" >> logs/a-revision.log
