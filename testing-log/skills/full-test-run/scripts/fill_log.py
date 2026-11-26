"""Step 4: copy <work_dir>/results/*.json into the Runs and Run Sheet tabs of the runs log.

usage: python fill_log.py <config_dir>
"""
import sys, json, glob
import openpyxl
import config as C

cfg = C.load(sys.argv[1]); S = cfg["scope"]
log = C.runs_log(cfg)
wb = openpyxl.load_workbook(log); ws = wb["Runs"]
h = [c.value for c in ws[1]]; col = {k: i + 1 for i, k in enumerate(h)}
rows = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1)}
sheet = wb["Run Sheet"]; srow = {sheet.cell(r, 5).value: r for r in range(2, sheet.max_row + 1)}
base_lang = S.get("base_language", "en"); tnote = S.get("translation_method_non_base", "none")
n = 0
for f in sorted(glob.glob(C.work(cfg, "results", "*.json"))):
    d = json.load(open(f)); r = rows[d["run_id"]]
    rl = d["response_language"].split()[0]
    vals = {"model_version": d["model_version"], "time_start_utc": d["time_start_utc"], "time_end_utc": d["time_end_utc"],
            "outcome_status": d["outcome_status"], "response_language": rl, "response_words": d["response_words"],
            "notes": d["notes"] + (" " + d["extra_note"] if d.get("extra_note") else "")}
    if rl != base_lang or ws.cell(r, col["prompt_language"]).value != base_lang:
        vals["translation_method"] = tnote
    if d["turns"] > 2:
        vals["prompt_turns"] = d.get("prompt_turns_sent", ws.cell(r, col["prompt_turns"]).value)
    for k, v in vals.items(): ws.cell(r, col[k], v)
    sheet.cell(srow[d["run_id"]], 7, d["outcome_status"]); n += 1
wb.save(log); print("filled", n)
