"""Step 4b: score the filled re-audit sheet.

usage: python reaudit_report.py <config_dir>

Every check cell must hold one of reaudit.result_values (pass / fail / n/a), and every fail needs a note.
Error rate = fails / (passes + fails), overall, per check and per stratum. Writes tab "Re-audit result" into the
re-audit workbook and prints PASS when the sheet is complete and the overall error rate is at most
reaudit.max_error_rate, otherwise FAIL (exit 1). Fixes found here are made in the source files by the owner and
logged in deviations; this script only reports.
"""
import sys
import openpyxl
from openpyxl.styles import Font
import config as C

cfg = C.load(sys.argv[1]); RA = cfg["reaudit"]
path = C.out(cfg, "reaudit_workbook"); wb = openpyxl.load_workbook(path); ws = wb["Re-audit"]
hdr = [c.value for c in ws[1]]; ok_vals = [v.lower() for v in RA.get("result_values", ["pass", "fail", "n/a"])]
key = "tool" if RA.get("stratify_by", "tool") == "tool" else RA.get("stratify_by")
problems, tally, fails = [], {}, []
for row in ws.iter_rows(min_row=2, values_only=True):
    d = dict(zip(hdr, row))
    if not d.get("audit_id"): continue
    for c in RA["checks"]:
        v = C.s(d.get(c["id"])).lower(); note = C.s(d.get(f"{c['id']} note"))
        if v not in ok_vals: problems.append(f"{d['audit_id']} {c['id']}: '{v}' is not one of {ok_vals}"); continue
        t = tally.setdefault((c["id"], C.s(d.get(key))), {"pass": 0, "fail": 0, "n/a": 0}); t[v] = t.get(v, 0) + 1
        if v == "fail":
            fails.append((d["audit_id"], d["blind_id"], c["id"], note))
            if not note: problems.append(f"{d['audit_id']} {c['id']}: fail without a note")
    for f in ("auditor", "audited_on"):
        if not C.s(d.get(f)): problems.append(f"{d['audit_id']}: {f} is empty")
def rate(p, f): return None if p + f == 0 else round(f / (p + f), 3)
P = sum(t["pass"] for t in tally.values()); F = sum(t["fail"] for t in tally.values())
overall = rate(P, F)
if "Re-audit result" in wb.sheetnames: del wb["Re-audit result"]
w = wb.create_sheet("Re-audit result"); w.append(["level", "item", "pass", "fail", "n/a", "error rate"])
w.append(["overall", "all checks", P, F, sum(t["n/a"] for t in tally.values()), overall])
for cid in [c["id"] for c in RA["checks"]]:
    p = sum(t["pass"] for (c, _), t in tally.items() if c == cid); f = sum(t["fail"] for (c, _), t in tally.items() if c == cid)
    w.append(["check", cid, p, f, sum(t["n/a"] for (c, _), t in tally.items() if c == cid), rate(p, f)])
for s in sorted({s for _, s in tally}):
    p = sum(t["pass"] for (_, x), t in tally.items() if x == s); f = sum(t["fail"] for (_, x), t in tally.items() if x == s)
    w.append([key, s, p, f, sum(t["n/a"] for (_, x), t in tally.items() if x == s), rate(p, f)])
w.append([]); w.append(["failures", "blind_id", "check", "note"])
for a in fails: w.append(list(a))
for c in w[1]: c.font = Font(bold=True)
wb.save(path)
for p in problems: print(p)
for a in fails: print(f"FAIL-ITEM {a[0]} {a[1]} {a[2]}: {a[3]}")
lim = RA.get("max_error_rate", 0.05)
print(f"checks done {P + F}, fails {F}, error rate {overall} (limit {lim}); sheet problems {len(problems)}")
ok = not problems and overall is not None and overall <= lim
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
