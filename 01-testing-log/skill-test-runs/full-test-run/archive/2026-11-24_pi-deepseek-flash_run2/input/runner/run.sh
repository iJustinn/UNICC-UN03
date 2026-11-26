#!/bin/zsh
# usage: ./run.sh RUN_ID   (e.g. ./run.sh AH04-T1-R1). One run on that run's tool; prints RESULT {...} or an error line.
D=${0:A:h}; W="$D/../work"; id=$1; T=$(echo $id | cut -d- -f2)
[ -z "$id" ] && { echo "usage: ./run.sh RUN_ID"; exit 2; }
mkdir -p "$W/results" "$W/raw"
{ echo "globalThis.RUN_ID = \"$id\";"; cat "$D/runner.mjs"; } > "$W/.cur-$T.mjs"
echo "=== $id $(date -u +%FT%TZ)" >> "$W/runlog-$T.txt"
ego-browser nodejs < "$W/.cur-$T.mjs" 2>&1 | grep -v "ego-browser:notice" | tee -a "$W/runlog-$T.txt" | grep -E "RESULT|Error|RATE_LIMITED|HOLD"
