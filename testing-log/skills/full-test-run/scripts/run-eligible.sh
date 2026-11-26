#!/bin/zsh
# usage: zsh run-eligible.sh   Runs every run that may start now (eligible.py), one stream per tool, tools in parallel.
# Progress lines start with [RUN_ID]. The waiting count from eligible.py goes to stderr and is shown at the end.
D=${0:A:h}; SK="${SKILL_SCRIPTS:-$D/../../skills/full-test-run/scripts}"   # set SKILL_SCRIPTS if the skill lives elsewhere; CFG="$D/../config"
ids=$(cd "$SK" && python3 eligible.py "$CFG")
if [ -z "$ids" ]; then echo "nothing eligible right now:"; (cd "$SK" && python3 eligible.py "$CFG" > /dev/null); exit 0; fi
echo "starting: $ids"
for T in T1 T2 T3 T4; do
  ( for id in ${=ids}; do [[ "$id" == *-$T-* ]] && "$D/run.sh" "$id"; done ) &
done
wait
(cd "$SK" && python3 eligible.py "$CFG" > /dev/null)
