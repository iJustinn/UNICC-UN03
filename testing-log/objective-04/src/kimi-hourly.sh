#!/bin/zsh
# Retry remaining Kimi runs on test-account-email-2-redacted only, once per hour, until all 64 done (max 96 tries).
D=${0:A:h}; cd $D
for n in $(seq 1 96); do
  for r in $(../venv/bin/python -I -c "
import json,os
P=json.load(open('prompts.json'))['runs']
print(' '.join(r for r in P if '-T2-' in r and not os.path.exists('results/'+r+'.json')))"); do echo $r >> failed-cleared.txt; done
  echo "--- try $n $(TZ=America/New_York date '+%F %H:%M ET')"
  ./kimi-drain.sh
  [ $(ls results | grep -c -- -T2-) -ge 64 ] && { echo "KIMI COMPLETE"; break; }
  sleep 1800
done
