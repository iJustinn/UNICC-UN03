#!/bin/zsh
# usage: ./run-eligible.sh   Runs every run that may start now (eligible.py), one stream per tool, 4 tools in parallel.
D=${0:A:h}; SK="$D/../../skills/full-test-run/scripts"; CFG="$D/../config"
ids=$(cd "$SK" && python3 eligible.py "$CFG")
if [ -z "$ids" ]; then echo "nothing eligible right now:"; (cd "$SK" && python3 eligible.py "$CFG" > /dev/null); exit 0; fi
echo "starting: $ids"
for T in T1 T2 T3 T4; do
  ( for id in ${=ids}; do [[ "$id" == *-$T-* ]] && "$D/run.sh" "$id"; done ) &
done
wait
(cd "$SK" && python3 eligible.py "$CFG" > /dev/null)
