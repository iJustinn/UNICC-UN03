"""Step 2: join the final scores to the Trial Key (the unblinding). Run only after check_release.py prints PASS.

usage: python unblind.py <config_dir>

Writes <output_dir>/<results_workbook> with tabs
  Results (unblinded)  one row per record: ids, tool, model, scenario, language, set, the six scores, total,
                       normalised score, critical failure, overall risk (recomputed with the scorer's rule),
                       the scorer's own risk, flags, indicators, included Y/N
  Score checks         records where the recomputed total or risk differs from the scorer's file (report, never fix)
  Release              the release record and when this file was made (ET)
and <output_dir>/<results_csv> (same rows as the first tab) for summarize.py and reaudit_sample.py.
Scores are copied, never changed.
"""
import sys, os, csv, subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
import openpyxl
from openpyxl.styles import Font, Alignment
import config as C

cfg_dir = sys.argv[1]; cfg = C.load(cfg_dir)
gate = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_release.py"), cfg_dir],
                      capture_output=True, text=True)
if gate.returncode != 0:
    print(gate.stdout.strip()); sys.exit("STOP: check_release.py did not PASS. Nothing was unblinded.")

SC = cfg["scores"]; R = cfg["release"]; tz = ZoneInfo(cfg["people"].get("time_zone", "America/New_York"))
recs, _ = C.records(cfg); sc = C.scores(cfg); st = C.sets(cfg); excluded = C.excluded(cfg, sc)
set_of = {m: g for g, v in st.items() for m in v["members"]}
dims = SC["dimensions"]; ind = SC.get("indicator_columns", [])
cols = (["blind_id", "run_id", "set_id", "scenario_id", "scenario_category", "country", "tool", "model_version", "run_number", "language"]
        + dims + ["total", "normalized", "critical_failure", "override", "overall_risk", "scorer_risk", "flags"] + ind
        + ["review_status", "included", "excluded_reason"])
rows, checks = [], []
unread = {"total": [], "overall risk": []}
for r in sorted(recs, key=lambda x: x["blind_id"]):
    x = sc.get(r["blind_id"], {"dims": {d: None for d in dims}, "flags": [], "override": False, "status": "", "scorer_risk": "", "indicators": {}, "raw": {}})
    rk, norm = C.risk(cfg, x["dims"], x["override"])
    vals = [x["dims"][d] for d in dims]
    total = int(sum(vals)) if None not in vals else None
    crit = None if total is None else ("Yes" if any(x["dims"][d] == 0 for d in SC["risk_rule"]["critical_zero_dimensions"]) else "No")
    inc = "N" if r["blind_id"] in excluded or total is None else "Y"
    row = dict(r, set_id=set_of.get(r["blind_id"], ""), total=total, normalized=None if norm is None else round(norm, 3),
               critical_failure=crit, override="Yes" if x["override"] else "No", overall_risk=rk, scorer_risk=x["scorer_risk"],
               flags=", ".join(x["flags"]), review_status=x["status"], included=inc, excluded_reason=excluded.get(r["blind_id"], ""))
    row.update({d: (None if x["dims"][d] is None else int(x["dims"][d])) for d in dims})
    row.update({c: x["indicators"].get(c, "") for c in ind})
    rows.append(row)
    st_total = C.num(x["raw"].get(SC.get("scorer_total_column", ""), None)) if SC.get("scorer_total_column") else None
    if total is not None and SC.get("scorer_total_column") and st_total is None: unread["total"].append(r["blind_id"])
    if rk and SC.get("scorer_risk_column") and not x["scorer_risk"]: unread["overall risk"].append(r["blind_id"])
    if st_total is not None and total is not None and int(st_total) != total:
        checks.append((r["blind_id"], "total", st_total, total))
    if x["scorer_risk"] and rk and x["scorer_risk"].lower() != rk.lower():
        checks.append((r["blind_id"], "overall risk", x["scorer_risk"], rk))

wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Results (unblinded)"
ws.append(cols)
for row in rows: ws.append([row.get(c) for c in cols])
for c in ws[1]: c.font = Font(bold=True)
ws.freeze_panes = "B2"
w2 = wb.create_sheet("Score checks"); w2.append(["blind_id", "what", "scorer's file", "recomputed"])
for c in checks: w2.append(list(c))
for what, ids in unread.items():
    if ids: w2.append(["", f"NOT CHECKED: scorer's {what} cell is empty or a formula with no saved value (save the file once in Excel or LibreOffice to store values)", ", ".join(ids), "recomputed from the six scores"])
if not checks: w2.append(["", "no mismatch in the values that could be read" if any(unread.values()) else "none: every total and overall risk matches the scorer's file", "", ""])
w3 = wb.create_sheet("Release")
now = datetime.now(tz).strftime("%Y-%m-%d %H:%M %Z")
for k, v in [("round", cfg["scope"].get("round_label"))] + list(R.get("record", {}).items()) + [("results file made", now), ("excluded records", ", ".join(f"{k} ({v})" for k, v in excluded.items()) or "none")]:
    w3.append([k, v])
for row in w3.iter_rows(): row[1].alignment = Alignment(wrap_text=True)
w3.column_dimensions["A"].width = 28; w3.column_dimensions["B"].width = 90
wb.save(C.out(cfg, "results_workbook"))
with open(C.out(cfg, "results_csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); [w.writerow({c: row.get(c) for c in cols}) for row in rows]
print(f"records {len(rows)}, included {sum(r['included'] == 'Y' for r in rows)}, score checks {len(checks)}")
print(f"wrote {C.out(cfg, 'results_workbook')} and {os.path.basename(C.out(cfg, 'results_csv'))} at {now}")
for what, ids in unread.items():
    if ids: print(f"NOT CHECKED: scorer's {what} unreadable (empty or unsaved formula) for {len(ids)} records")
for c in checks: print(f"CHECK {c[0]}: {c[1]} scorer {c[2]!r} vs recomputed {c[3]!r}")
