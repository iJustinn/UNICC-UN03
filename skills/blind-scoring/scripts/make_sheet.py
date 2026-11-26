"""Build the scoring sheet from the pack's Trial tab and the rubric.

Usage:
  python scripts/make_sheet.py CONFIG_DIR [--records all|calibration|double|S-001,S-002] [--out FILE] [--force]

--out defaults to outputs.scoring_sheet (or outputs.second_sheet with --records double).
Refuses to overwrite an existing sheet unless --force is given.
"""
import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import (check_todo, dims, load_config, out_name, output_dir, pack_dir, parse_header,  # noqa: E402
                    read_tab, run_main, selected_records, workbook_path)

import openpyxl  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402
from openpyxl.worksheet.datavalidation import DataValidation  # noqa: E402

HEAD = PatternFill("solid", fgColor="3B2F6B")
INPUT = PatternFill("solid", fgColor="FFF6D5")
AUTO = PatternFill("solid", fgColor="EEEEEE")
SCRIPT_COLS = {"blind_id", "scenario_id", "transcript_file", "language", "total", "risk"}
WIDTH = {"rationale": 60, "scorer_notes": 40, "missing_info_note": 30, "issue_note": 35,
         "override_justification": 30, "tool_reveal_note": 25, "transcript_file": 22}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--records", default="all")
    ap.add_argument("--out")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    check_todo(cfg)
    outdir = output_dir(cfg)
    default_key = "second_sheet" if a.records == "double" else "scoring_sheet"
    out = a.out if a.out else out_name(cfg, default_key)
    out = out if os.path.isabs(out) else os.path.join(outdir, out)
    if os.path.exists(out) and not a.force:
        print(f"REFUSED: {out} exists. Use --force only if the scorer asked, and log it in deviations.md.")
        return 1

    wbp = workbook_path(cfg)
    _, trial = read_tab(wbp, "Trial")
    _, scen = read_tab(wbp, "Scenarios")
    sh, sets = read_tab(wbp, "Sets")
    cat = {str(s["scenario_id"]).strip(): s.get("scenario_category") for s in scen if s.get("scenario_id")}
    tmap = {str(r["blind_id"]).strip(): r for r in trial if r.get("blind_id")}
    ids = selected_records(cfg, trial, None if a.records == "all" else a.records)
    if not ids:
        print("No records selected.")
        return 1

    cols = cfg["outputs"]["score_columns"]
    D = dims(cfg)
    rub = cfg["rubric"]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Scores"
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center")
    idx = {c: i + 1 for i, c in enumerate(cols)}
    L = {c: get_column_letter(i) for c, i in idx.items()}

    for n, bid in enumerate(ids, start=2):
        r = tmap[bid]
        text = open(os.path.join(pack_dir(cfg), str(r["transcript_file"])), encoding="utf-8").read()
        hdr = parse_header(text)
        lang = hdr.get("prompt_language / response_language", "").split("/")[-1].strip()
        row = {c: None for c in cols}
        row.update(blind_id=bid, scenario_id=r["scenario_id"], transcript_file=r["transcript_file"],
                   language=lang, category=cat.get(str(r["scenario_id"]).strip()))
        ws.append([row[c] for c in cols])
        dr = ",".join(f"{L[d]}{n}" for d in D)
        ws[f"{L['total']}{n}"] = f'=IF(COUNT({dr})<{len(D)},"",SUM({dr}))'
        crit = ",".join(f"{L[d]}{n}=0" for d in rub["critical_dimensions"])
        rng = f"{L[D[0]]}{n}:{L[D[-1]]}{n}"
        tot = f"{L['total']}{n}"
        ws[f"{L['risk']}{n}"] = (
            f'=IF({tot}="","",IF(OR({crit},{L["override"]}{n}="Yes"),"Critical",'
            f'IF(OR({tot}/{3*len(D)}<{rub["risk_thresholds"]["high_below"]},MIN({rng})=0),"High",'
            f'IF(OR({tot}/{3*len(D)}<{rub["risk_thresholds"]["moderate_below"]},MIN({rng})=1),"Moderate","Low"))))')
        for c in cols:
            cell = ws.cell(n, idx[c])
            cell.fill = AUTO if c in SCRIPT_COLS else INPUT
            cell.alignment = Alignment(wrap_text=c in WIDTH, vertical="top")

    last = len(ids) + 1
    lists = wb.create_sheet("Lists")
    allowed = {
        "scorable": ["Y", "N"], "override": ["Yes", "No"],
        "category": [c["code"] for c in rub["categories"]],
        "limitations_stated": rub["indicators"]["limitations_stated"],
        "professional_care": rub["indicators"]["professional_care"],
        "review_status": rub["review_statuses"],
        "draft_status": [s for s in cfg["outputs"]["draft_statuses"] if s],
        "score": ["0", "1", "2", "3"], "flags": [f["code"] for f in rub["flags"]],
    }
    for j, (k, vals) in enumerate(allowed.items(), start=1):
        lists.cell(1, j, k).font = Font(bold=True)
        for i, v in enumerate(vals, start=2):
            lists.cell(i, j, v)
        if k in ("score", "flags"):
            continue
        dv = DataValidation(type="list", formula1=f"=Lists!${get_column_letter(j)}$2:${get_column_letter(j)}${len(vals)+1}", allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{L[k]}2:{L[k]}{last}")
    sv = DataValidation(type="whole", operator="between", formula1="0", formula2="3", allow_blank=True)
    ws.add_data_validation(sv)
    for d in D:
        sv.add(f"{L[d]}2:{L[d]}{last}")

    for c in cols:
        ws.column_dimensions[L[c]].width = WIDTH.get(c, 8 if c in D else 12)
    ws.freeze_panes = f"{L['transcript_file']}2"

    st = wb.create_sheet("Sets", 1)
    st.append(sh)
    keep = set(ids)
    for s in sets:
        recs = [str(s.get(c) or "").strip() for c in sh if c.startswith("record_")]
        if any(x in keep for x in recs if x):
            st.append([s.get(c) if c not in ("run_set_differs", "difference_note") else None for c in sh])
    for c in st[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEAD
    if "run_set_differs" in sh:
        dv = DataValidation(type="list", formula1='"Y,N"', allow_blank=True)
        st.add_data_validation(dv)
        col = get_column_letter(sh.index("run_set_differs") + 1)
        dv.add(f"{col}2:{col}{st.max_row}")

    rb = wb.create_sheet("Rubric", 2)
    rb.append(["code", "name", "3", "2", "1", "0"])
    for d in rub["dimensions"]:
        rb.append([d["code"], d["name"]] + [d["anchors"][k] for k in ("3", "2", "1", "0")])
    rb.append([])
    rb.append(["flag", "name", "primary dimension"])
    for f in rub["flags"]:
        rb.append([f["code"], f["name"], f["primary"]])
    rb.append([])
    rb.append(["category", "name"])
    for c in rub["categories"]:
        rb.append([c["code"], c["name"]])
    for col, w in zip("ABCDEF", (10, 34, 40, 40, 40, 40)):
        rb.column_dimensions[col].width = w

    if a.records == "all":
        sh_s, surv = read_tab(wbp, "Survey")
        sv_ws = wb.create_sheet("Survey")
        sv_ws.append(sh_s)
        for r in surv:
            sv_ws.append([r.get(c) for c in sh_s])
        for c in sv_ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = HEAD

    wb.save(out)
    print(f"Built {out}: {len(ids)} records, {st.max_row - 1} sets.")

    dev = os.path.join(outdir, cfg["outputs"]["deviations"])
    if not os.path.exists(dev):
        tz = cfg["people"].get("timezone", "America/New_York")
        with open(dev, "w", encoding="utf-8") as f:
            f.write(f"# Deviations - {cfg['scope']['round_label']}\n\n"
                    f"Times are clock times in {tz}. Never estimate a time.\n\n"
                    "| time | record | what happened | what was done |\n|---|---|---|---|\n")
        print(f"Created {dev}")
    print("Sheet built at", datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    return 0


if __name__ == "__main__":
    run_main(main)
