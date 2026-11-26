#!/bin/zsh
# usage: run.sh RUN_ID [RUN_ID ...]  — runs each sequentially, logs to runlog.txt
D=${0:A:h}
for id in "$@"; do
  { echo "globalThis.RUN_ID = \"$id\";"; cat "$D/runner-o4.mjs"; } > "$D/.cur.mjs"
  echo "=== $id $(date -u +%FT%TZ)" >> "$D/runlog.txt"
  ego-browser nodejs < "$D/.cur.mjs" 2>&1 | grep -v "ego-browser:notice" | tee -a "$D/runlog.txt" | grep -E "RESULT|Error|error" 
done
