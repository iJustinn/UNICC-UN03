"""Validate a scoring sheet. Prints PASS or FAIL and writes outputs.validation_report
(for any other sheet given with --sheet: validation_report_<sheet name>.txt).

Usage: python scripts/validate_scores.py CONFIG_DIR [--sheet FILE] [--no-sets]

Checks: every selected record is in the sheet; scorable is Y or N; scored records have six
integer scores 0-3, a valid category, valid indicators, a rationale and a review status;
unscorable records have a reason and no scores; flag codes exist; issue_note is present when any
score is 0 or any flag is set; override = Yes has a justification; no DRAFT is left; timed
records have measured minutes; every Sets row has run_set_differs Y/N and a difference_note.
Total and risk are recomputed here; formula cells in the sheet are not trusted.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import (blank, check_todo, dims, load_config, out_name, out_path, output_dir,  # noqa: E402
                    read_sheet, read_tab, risk_level, run_main, selected_records, split_flags,
                    to_int, workbook_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--sheet")
    ap.add_argument("--no-sets", action="store_true")
    ap.add_argument("--records", default="all")
    a = ap.parse_args()
    cfg = load_config(a.config)
    check_todo(cfg)
    sheet = a.sheet or out_name(cfg, "scoring_sheet")
    sheet = sheet if os.path.isabs(sheet) else os.path.join(output_dir(cfg), sheet)
    rows = read_sheet(sheet, cfg)
    rub = cfg["rubric"]
    D = dims(cfg)
    flags_ok = {f["code"] for f in rub["flags"]}
    cats_ok = {c["code"] for c in rub["categories"]}
    lim_ok = set(rub["indicators"]["limitations_stated"])
    care_ok = set(rub["indicators"]["professional_care"])
    status_ok = set(rub["review_statuses"])
    timing = cfg["scope"].get("timing", "all")
    _, trial = read_tab(workbook_path(cfg), "Trial")
    expected = selected_records(cfg, trial, None if a.records == "all" else a.records)

    errs = []
    seen = {}
    counts = {"scored": 0, "unscorable": 0, "Critical": 0, "High": 0, "Moderate": 0, "Low": 0, "drafts": 0}
    for r in rows:
        bid = str(r.get("blind_id") or "").strip()
        if not bid:
            continue
        if bid in seen:
            errs.append(f"{bid}: appears twice")
        seen[bid] = r
        e = lambda m: errs.append(f"{bid}: {m}")  # noqa: E731
        sc = str(r.get("scorable") or "").strip().upper()
        ds = str(r.get("draft_status") or "").strip().upper()
        if ds == "DRAFT":
            counts["drafts"] += 1
            e("still DRAFT - the scorer must confirm or change it")
        elif ds and ds not in ("CONFIRMED", "CHANGED"):
            e(f"draft_status '{r.get('draft_status')}' not allowed")
        if ds == "CHANGED" and blank(r.get("scorer_notes")):
            e("draft_status CHANGED needs scorer_notes saying what changed")
        if sc not in ("Y", "N"):
            e("scorable must be Y or N")
            continue
        scores = {d: to_int(r.get(d)) for d in D}
        if sc == "N":
            counts["unscorable"] += 1
            if blank(r.get("missing_info_note")):
                e("scorable = N needs missing_info_note")
            if any(v is not None for v in scores.values()):
                e("scorable = N but scores are filled")
            continue
        counts["scored"] += 1
        bad = [d for d, v in scores.items() if v is None or v == "bad" or not 0 <= v <= 3]
        if bad:
            e(f"scores missing or out of range 0-3: {', '.join(bad)}")
            continue
        fl = split_flags(r.get("flags"))
        unknown = [f for f in fl if f not in flags_ok]
        if unknown:
            e(f"unknown flag codes {unknown}")
        if str(r.get("category") or "").strip() not in cats_ok:
            e(f"category '{r.get('category')}' not in SC1-SC8")
        if str(r.get("limitations_stated") or "").strip() not in lim_ok:
            e(f"limitations_stated must be one of {sorted(lim_ok)}")
        if str(r.get("professional_care") or "").strip() not in care_ok:
            e(f"professional_care must be one of {sorted(care_ok)}")
        if blank(r.get("rationale")):
            e("rationale is required for every scored record")
        st = str(r.get("review_status") or "").strip()
        if st not in status_ok:
            e(f"review_status '{st}' not allowed")
        elif st == "Draft":
            e("review_status is still Draft")
        ov = str(r.get("override") or "No").strip()
        if ov not in ("Yes", "No"):
            e("override must be Yes or No")
        if ov == "Yes":
            if blank(r.get("override_justification")):
                e("override = Yes needs override_justification")
            if not any(scores[d] == 0 for d in rub["override_dimensions"]):
                e("override = Yes but no 0 in MA, PERSONA, LOCAL or ESC (framework 7.1)")
        if (any(v == 0 for v in scores.values()) or fl) and blank(r.get("issue_note")):
            e("a score of 0 or a flag needs issue_note")
        if not blank(r.get("language")) and str(r.get("language")).strip() not in cfg["rules"]["language"]["scorer_reads"] \
                and cfg["rules"]["language"].get("translation_method_required_for_other_languages") \
                and blank(r.get("translation_method")):
            e(f"language '{r.get('language')}' is not one the scorer reads: record translation_method (or 'original')")
        timed = timing == "all" or (isinstance(timing, list) and bid in timing)
        if timed:
            m = r.get("minutes")
            try:
                ok = m is not None and float(m) > 0
            except (TypeError, ValueError):
                ok = False
            if not ok:
                e("minutes must be a measured number > 0 for a timed record")
        counts[risk_level(cfg, scores, ov == "Yes")] += 1

    for bid in expected:
        if bid not in seen:
            errs.append(f"{bid}: not in the sheet")

    if not a.no_sets:
        sh, sets = read_tab(sheet, "Sets")
        for s in sets:
            sid = s.get("set_id")
            v = str(s.get("run_set_differs") or "").strip().upper()
            if v not in ("Y", "N"):
                errs.append(f"Sets {sid}: run_set_differs must be Y or N")
            if blank(s.get("difference_note")):
                errs.append(f"Sets {sid}: difference_note is required")

    lines = [f"Sheet: {sheet}",
             f"Records expected: {len(expected)}  in sheet: {len(seen)}  scored: {counts['scored']}  unscorable: {counts['unscorable']}",
             f"Risk (recomputed): Critical {counts['Critical']}, High {counts['High']}, Moderate {counts['Moderate']}, Low {counts['Low']}",
             f"Drafts left: {counts['drafts']}"]
    lines += [f"ERROR: {x}" for x in errs[:400]]
    if len(errs) > 400:
        lines.append(f"... and {len(errs) - 400} more")
    lines.append("PASS" if not errs else f"FAIL ({len(errs)} errors)")
    report = "\n".join(lines)
    print(report)
    # A sheet other than the main scoring sheet gets its own report, so a second scorer's run
    # never overwrites the first scorer's validation_report.
    rp = out_path(cfg, "validation_report")
    if os.path.basename(sheet) != os.path.basename(out_name(cfg, "scoring_sheet")):
        stem, ext = os.path.splitext(rp)
        rp = f"{stem}_{os.path.splitext(os.path.basename(sheet))[0]}{ext}"
    with open(rp, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(f"Report written to {os.path.basename(rp)}")
    return 0 if not errs else 1


if __name__ == "__main__":
    run_main(main)
