"""Step 4a: draw the re-audit sample and build the re-audit sheet.

usage: python reaudit_sample.py <config_dir> [--force]

Draws reaudit.share of all records (default 10%), stratified by reaudit.stratify_by (default tool), at least
reaudit.min_per_stratum per stratum, with the fixed reaudit.seed, so anyone can redraw the same sample.
Writes <reaudit_workbook>: tab "Re-audit" (one row per sampled record, a result + note column per check, auditor,
date, minutes) and tab "Checks" (what each check means). Refuses to overwrite a sheet that already has results
unless --force is given.
"""
import sys, os, math, random, csv
import openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
import config as C

cfg = C.load(sys.argv[1]); RA = cfg["reaudit"]; S = cfg["scope"]
res = C.out(cfg, "results_csv")
if not os.path.exists(res): sys.exit("STOP: run unblind.py first")
rows = list(csv.DictReader(open(res, encoding="utf-8")))
target = C.out(cfg, "reaudit_workbook")
if os.path.exists(target) and "--force" not in sys.argv:
    ws = openpyxl.load_workbook(target)["Re-audit"]
    if any(c.value not in (None, "") for row in ws.iter_rows(min_row=2, min_col=8) for c in row):
        sys.exit(f"STOP: {os.path.basename(target)} already has re-audit results. Use --force only if the owner agrees to redraw.")
_, runs = C.table(C.path(cfg, S["runs_log"]), S.get("runs_sheet", "Runs"), key="run_id")
runs = {C.s(r["run_id"]): r for r in runs}
key = RA.get("stratify_by", "tool"); rng = random.Random(RA["seed"])
strata = {}
for r in sorted(rows, key=lambda r: r["blind_id"]): strata.setdefault(r[key], []).append(r)
sample = []
for k in sorted(strata):
    grp = strata[k]; n = max(RA.get("min_per_stratum", 1), math.ceil(RA.get("share", 0.10) * len(grp)))
    sample += rng.sample(grp, min(n, len(grp)))
sample.sort(key=lambda r: r["blind_id"])
checks = RA["checks"]
wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Re-audit"
hdr = ["audit_id", "blind_id", "run_id", "tool", "scenario_id", "transcript_file", "screenshot_file"]
for c in checks: hdr += [c["id"], f"{c['id']} note"]
hdr += ["auditor", "audited_on", "minutes"]
ws.append(hdr)
for i, r in enumerate(sample, 1):
    rr = runs.get(r["run_id"], {})
    ws.append([f"RA-{i:02d}", r["blind_id"], r["run_id"], r["tool"], r["scenario_id"], C.s(rr.get("transcript_file")), C.s(rr.get("screenshot_file"))] + [""] * (2 * len(checks) + 3))
dv = DataValidation(type="list", formula1='"' + ",".join(RA.get("result_values", ["pass", "fail", "n/a"])) + '"', allow_blank=True); ws.add_data_validation(dv)
for j, c in enumerate(checks):
    col = openpyxl.utils.get_column_letter(8 + 2 * j); dv.add(f"{col}2:{col}{len(sample) + 1}")
for c in ws[1]: c.font = Font(bold=True)
ws.freeze_panes = "C2"
w2 = wb.create_sheet("Checks"); w2.append(["check", "what to compare", "counts as fail when"])
for c in checks: w2.append([c["id"], c["text"], c.get("fail_when", "")])
for row in w2.iter_rows():
    for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
w2.column_dimensions["B"].width = 70; w2.column_dimensions["C"].width = 50
w3 = wb.create_sheet("Sample"); w3.append(["item", "value"])
for k, v in [("population", len(rows)), ("sampled", len(sample)), ("share", RA.get("share", 0.10)), ("stratified by", key),
             ("seed", RA["seed"]), ("per stratum", ", ".join(f"{k}: {sum(1 for s in sample if s[key] == k)} of {len(strata[k])}" for k in sorted(strata)))]:
    w3.append([k, v])
wb.save(target)
print(f"sampled {len(sample)} of {len(rows)} records (seed {RA['seed']}, by {key}): " + ", ".join(s["blind_id"] for s in sample))
print(f"wrote {os.path.basename(target)}")
