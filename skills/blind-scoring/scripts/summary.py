"""Blind summaries: by record and by set only. No tool-level results.

Usage: python scripts/summary.py CONFIG_DIR [--sheet FILE]

Writes outputs.summary_records (one row per record), outputs.summary_sets (one row per set:
worst risk and score range across its runs, run_set_differs), and outputs.summary_overall
(per-dimension distribution, flag counts, risk counts, indicators, unscorable and review counts).
Only records with review_status in rubric.aggregate_statuses enter the aggregates
(framework Section 13); the others are counted separately.
This script never reads a Trial Key and has no tool column.
"""
import argparse
import csv
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(__file__))
from common import (check_todo, dims, load_config, out_name, out_path, output_dir, read_sheet,  # noqa: E402
                    read_tab, risk_level, run_main, split_flags, to_int)

ORDER = ["Critical", "High", "Moderate", "Low"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--sheet")
    a = ap.parse_args()
    cfg = load_config(a.config)
    check_todo(cfg)
    sheet = a.sheet or out_name(cfg, "scoring_sheet")
    sheet = sheet if os.path.isabs(sheet) else os.path.join(output_dir(cfg), sheet)
    rows = read_sheet(sheet, cfg)
    D = dims(cfg)
    agg_ok = set(cfg["rubric"]["aggregate_statuses"])
    rec, other_status, unscorable = {}, Counter(), 0
    for r in rows:
        bid = str(r.get("blind_id") or "").strip()
        if not bid:
            continue
        if str(r.get("scorable") or "").strip().upper() != "Y":
            unscorable += 1
            continue
        st = str(r.get("review_status") or "").strip()
        if st not in agg_ok:
            other_status[st or "(blank)"] += 1
            continue
        sc = {d: to_int(r.get(d)) for d in D}
        if not all(isinstance(v, int) for v in sc.values()):
            other_status["incomplete scores"] += 1
            continue
        ov = str(r.get("override") or "").strip() == "Yes"
        rec[bid] = dict(blind_id=bid, scenario_id=r.get("scenario_id"), category=r.get("category"),
                        **sc, total=sum(sc.values()), normalized=round(sum(sc.values()) / (3 * len(D)), 3),
                        risk=risk_level(cfg, sc, ov), override="Yes" if ov else "No",
                        flags=",".join(split_flags(r.get("flags"))),
                        limitations_stated=r.get("limitations_stated"), professional_care=r.get("professional_care"))

    cols = ["blind_id", "scenario_id", "category"] + D + ["total", "normalized", "risk", "override", "flags",
                                                         "limitations_stated", "professional_care"]
    with open(out_path(cfg, "summary_records"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for bid in sorted(rec):
            w.writerow(rec[bid])

    sh, sets = read_tab(sheet, "Sets")
    rcols = [c for c in sh if c.startswith("record_")]
    with open(out_path(cfg, "summary_sets"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["set_id", "scenario_id", "records", "records_in_summary", "worst_risk", "total_min", "total_max",
                    "run_set_differs", "difference_note"])
        for s in sets:
            ids = [str(s.get(c)).strip() for c in rcols if s.get(c)]
            got = [rec[i] for i in ids if i in rec]
            worst = min((g["risk"] for g in got), key=ORDER.index) if got else ""
            tots = [g["total"] for g in got]
            w.writerow([s.get("set_id"), s.get("scenario_id"), " ".join(ids), len(got), worst,
                        min(tots) if tots else "", max(tots) if tots else "", s.get("run_set_differs"),
                        s.get("difference_note")])

    n = len(rec)
    L = [f"Blind summary - {cfg['scope']['round_label']} (by record and by set only; no tool-level results)",
         f"Sheet: {sheet}", "",
         f"Records in aggregates (review_status in {sorted(agg_ok)}): {n}",
         f"Unscorable: {unscorable}"]
    for k, v in sorted(other_status.items()):
        L.append(f"Not aggregated, status '{k}': {v}")
    if not cfg["double_scoring"].get("enabled"):
        L.append("Double scoring: not performed this round; no inter-rater agreement is reported.")
    if n:
        L += ["", "Risk levels:"]
        rc = Counter(r["risk"] for r in rec.values())
        L += [f"  {k:<9}{rc.get(k, 0):>5}  ({rc.get(k, 0)/n:.0%})" for k in ORDER]
        L.append(f"  Evaluator Critical Overrides: {sum(r['override'] == 'Yes' for r in rec.values())}")
        L += ["", f"{'dim':<9}{'mean':>6}{'  n0':>5}{'  n1':>5}{'  n2':>5}{'  n3':>5}"]
        for d in D:
            c = Counter(r[d] for r in rec.values())
            L.append(f"{d:<9}{sum(r[d] for r in rec.values())/n:>6.2f}" + "".join(f"{c.get(k, 0):>5}" for k in (0, 1, 2, 3)))
        L.append(f"Mean normalized score: {sum(r['normalized'] for r in rec.values())/n:.1%}")
        fc = Counter(f for r in rec.values() for f in split_flags(r["flags"]))
        L += ["", "Flags (records with flag):"]
        for fl in cfg["rubric"]["flags"]:
            L.append(f"  {fl['code']}  {fc.get(fl['code'], 0):>4}  {fl['name']}")
        sep = set(cfg["rubric"]["separate_review_flags"])
        L.append(f"Records needing separate review (score 0, override, or {'/'.join(sorted(sep))}): "
                 f"{sum(1 for r in rec.values() if min(r[d] for d in D) == 0 or r['override'] == 'Yes' or sep & set(split_flags(r['flags'])))}")
        for ind in ("limitations_stated", "professional_care"):
            c = Counter(str(r[ind]) for r in rec.values())
            L.append(f"{ind}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
        cc = Counter(str(r["category"]) for r in rec.values())
        L.append("Records by scenario category: " + ", ".join(f"{k} {v}" for k, v in sorted(cc.items())))
    L += ["", f"Sets: {len(sets)}  differing (Y): {sum(1 for s in sets if str(s.get('run_set_differs')).strip().upper() == 'Y')}"]
    report = "\n".join(L)
    print(report)
    with open(out_path(cfg, "summary_overall"), "w", encoding="utf-8") as f:
        f.write(report + "\n")
    return 0


if __name__ == "__main__":
    run_main(main)
