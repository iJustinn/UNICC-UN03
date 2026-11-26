#!/bin/zsh
# Loop until all 256 runs have results; runs eligible ones in parallel by tool, else waits 5 min.
D=${0:A:h}; cd $D
for i in {1..400}; do
  ../venv/bin/python -I kimi_autoswitch.py 2>>switch.log
  ids=$(../venv/bin/python -I eligible.py 2>>sched.log)
  tail -1 sched.log
  rem=$(ls results | wc -l | tr -d ' ')
  [ "$rem" -ge 256 ] && { echo ALL DONE; break; }
  if [ -n "$ids" ]; then ./run-par.sh ${=ids} > /dev/null; else perl -e 'select(undef,undef,undef,300)'; fi
done
ls results | wc -l
