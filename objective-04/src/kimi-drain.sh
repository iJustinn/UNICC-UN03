#!/bin/zsh
# Run Kimi runs on current account until blocked; then try the next Google account; stop when all are blocked or done.
D=${0:A:h}; cd $D
ACCTS=()
i=1
while true; do
  rm -f hold-T2
  id=$(../venv/bin/python -I eligible.py 2>/dev/null | tr ' ' '\n' | grep -- -T2- | head -1)
  [ -z "$id" ] && { echo "NO MORE ELIGIBLE"; break; }
  { echo "globalThis.RUN_ID = \"$id\";"; cat runner-par.mjs; } > .cur-T2.mjs
  echo "=== $id $(date -u +%FT%TZ)" >> runlog-T2.txt
  rl0=$(wc -l < ratelimits.log)
  r=$(ego-browser nodejs < .cur-T2.mjs 2>&1 | grep -v notice | tee -a runlog-T2.txt | grep -E "RESULT|RATE_LIMITED|Error" | head -1 | cut -c1-100)
  echo "$id: $r"
  if echo "$r" | grep -q RESULT; then continue; fi
  rl1=$(wc -l < ratelimits.log)
  if echo "$r" | grep -q RATE_LIMITED || [ $rl1 -gt $rl0 ]; then
    [ $i -gt ${#ACCTS} ] && { echo "ALL ACCOUNTS BLOCKED"; break; }
    a=${ACCTS[$i]}; i=$((i+1))
    out=$({ echo "globalThis.TARGET = \"$a\";"; cat kimi-switch.mjs; } | ego-browser nodejs 2>&1 | grep -v notice)
    echo "$(date -u +%FT%TZ) -> $a (drain)
$out" >> switch.log
    echo "switch -> $a: $(echo "$out" | grep -E 'SWITCHED|Error' | cut -c1-80)"
    echo "$out" | grep -q "memory on: false" || { echo "SWITCH FAILED"; break; }
    echo "- $(date -u +%FT%TZ): Kimi block; switched to $a." >> deviations.md
  else
    echo "OTHER ERROR"; break
  fi
done
touch hold-T2
echo "Kimi done: $(ls results | grep -c -- -T2-)/64"
