"""Step 3 scheduler helper: print the run_ids that may start now, in block order.

usage: python eligible.py <config_dir> [--tool T2]

A run is eligible when it has no <work_dir>/results/<run_id>.json yet, its tool is not on hold
(<work_dir>/hold-<T#> holding an epoch-ms time in the future), and, for run n > 1, run n-1 of the same
scenario/tool/language finished at least scope.min_gap_minutes ago.
Failed attempts are NOT auto-retried here: decide on them yourself (see rules.md).
"""
import sys, json, glob, os, time, datetime as dt
import config as C

cfg = C.load(sys.argv[1]); S = cfg["scope"]
only = sys.argv[sys.argv.index("--tool") + 1] if "--tool" in sys.argv else None
P = json.load(open(C.prompts_path(cfg)))["runs"]
done = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(C.work(cfg, "results", "*.json"))}
order = S["block_order"]
ids = sorted(P, key=lambda r: (order.index(r[:2]), P[r]["run_number"], r))
now = time.time(); out = []; waiting = 0
for r in ids:
    if r in done: continue
    t = r.split("-")[1]
    if only and t != only: continue
    hf = C.work(cfg, f"hold-{t}")
    if os.path.exists(hf):
        v = open(hf).read().strip()
        if not v or now * 1000 < float(v): continue
    n = P[r]["run_number"]
    if n > 1:
        prev = done.get(r.replace(f"-R{n}", f"-R{n - 1}", 1))
        if not prev: waiting += 1; continue
        end = dt.datetime.fromisoformat(prev["time_end_utc"].replace("Z", "+00:00")).timestamp()
        if now - end < S["min_gap_minutes"] * 60: waiting += 1; continue
    out.append(r)
print(" ".join(out))
print(f"#done={len(done)} remaining={len(P) - len(done)} eligible={len(out)} waiting_for_gap={waiting}", file=sys.stderr)
