"""Print run_ids not yet done that may start now (run 2 only >=62 min after its run 1 ended). Block order."""
import json, glob, os, time, datetime as dt
P = json.load(open("prompts.json"))["runs"]
done = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob("results/*.json")}
order = ["MH", "FP", "AH", "FG", "IP", "LA"]
ids = sorted(P, key=lambda r: (order.index(r[:2]), P[r]["run_number"], r))
failed = {}
import collections
cleared = collections.Counter(open("failed-cleared.txt").read().split()) if os.path.exists("failed-cleared.txt") else collections.Counter()
for lf in glob.glob("runlog-T*.txt"):
    cur, buf = None, []
    for line in open(lf).read().split("\n") + ["=== END"]:
        if line.startswith("=== "):
            if cur and not any(k in "\n".join(buf) for k in ("RESULT", "HOLD", "too soon", "RATE_LIMITED")): failed[cur] = failed.get(cur, 0) + 1
            cur, buf = line.split()[1], []
        else: buf.append(line)
now = time.time(); out = []; waiting = 0
for r in ids:
    if r in done: continue
    hf = f"hold-{r.split('-')[1]}"
    if os.path.exists(hf):
        v = open(hf).read().strip()
        if not v or time.time() * 1000 < float(v): continue
    if failed.get(r, 0) > cleared[r]: continue  # failed once: needs manual review, never auto-retried
    if P[r]["run_number"] == 2:
        r1 = done.get(r.replace("-R2", "-R1"))
        if not r1: waiting += 1; continue
        end = dt.datetime.fromisoformat(r1["time_end_utc"].replace("Z", "+00:00")).timestamp()
        if now - end < 62 * 60: waiting += 1; continue
    out.append(r)
print(" ".join(out)); open("failed.txt","w").write("\n".join(k for k in failed if k not in done)); print(f"#remaining={len(P)-len(done)} eligible={len(out)} waiting={waiting}", file=__import__('sys').stderr)
