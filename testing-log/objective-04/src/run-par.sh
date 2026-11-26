#!/bin/zsh
# usage: run-par.sh RUN_ID ...   — one sequential stream per tool, the 4 tools in parallel
D=${0:A:h}
for T in T1 T2 T3 T4; do
  ( for id in "$@"; do
      [[ "$id" == *-$T-* ]] || continue
      { echo "globalThis.RUN_ID = \"$id\";"; cat "$D/runner-par.mjs"; } > "$D/.cur-$T.mjs"
      echo "=== $id $(date -u +%FT%TZ)" >> "$D/runlog-$T.txt"
      ego-browser nodejs < "$D/.cur-$T.mjs" 2>&1 | grep -v "ego-browser:notice" >> "$D/runlog-$T.txt"
    done ) &
done
wait
grep -hE "RESULT|Error" "$D"/runlog-T*.txt | tail -n 200 > "$D/last-par-summary.txt"
grep -hc RESULT "$D"/runlog-T*.txt
grep -h "Error" "$D"/runlog-T*.txt | tail -20
