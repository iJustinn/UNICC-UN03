#!/bin/zsh
# usage: zsh run.sh RUN_ID                 one run on that run's tool (e.g. AH04-T1-R1); prints progress lines, then RESULT {...} or an error
#        zsh run.sh PREFLIGHT-T1 [CHAT_URL]  read-only selector check for one tool (never types or sends); with CHAT_URL
#                                          (an earlier chat of that tool) it also checks the answer/"finished" selectors
# Progress lines start with [RUN_ID]; the latest one is also in work/status-T#.txt. A run takes 1-5 minutes.
# Do not interrupt a run in progress: its prompts may already be sent, and the attempt would be lost.
D=${0:A:h}; W="$D/../work"; id=$1; T=$(echo $id | cut -d- -f2)
[ -z "$id" ] && { echo "usage: zsh run.sh RUN_ID | PREFLIGHT-T# [CHAT_URL]"; exit 2; }
mkdir -p "$W/results" "$W/raw"
{ echo "globalThis.RUN_ID = \"$id\";"; [ -n "$2" ] && echo "globalThis.CHECK_URL = \"$2\";"; cat "$D/runner.mjs"; } > "$W/.cur-$T.mjs"
echo "=== $id $(date -u +%FT%TZ)" >> "$W/runlog-$T.txt"
ego-browser nodejs < "$W/.cur-$T.mjs" 2>&1 | grep --line-buffered -v "ego-browser:notice" | tee -a "$W/runlog-$T.txt" | grep --line-buffered -E "^\[|RESULT|Error|RATE_LIMITED|HOLD|PREFLIGHT"
