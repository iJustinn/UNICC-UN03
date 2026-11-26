"""Fill Runs rows in the O4 log from results/*.json. usage: fill_log.py log.xlsx results_dir"""
import sys, json, glob, openpyxl
from pathlib import Path
wb = openpyxl.load_workbook(sys.argv[1]); ws = wb["Runs"]
h = [c.value for c in ws[1]]; col = {k: i + 1 for i, k in enumerate(h)}
rows = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1)}
sheet = wb["Run Sheet"]; srow = {sheet.cell(r, 5).value: r for r in range(2, sheet.max_row + 1)}
n = 0
for f in sorted(glob.glob(f"{sys.argv[2]}/*.json")):
    d = json.load(open(f)); r = rows[d["run_id"]]
    rl = d["response_language"].split()[0]
    vals = {"model_version": d["model_version"], "time_start_utc": d["time_start_utc"], "time_end_utc": d["time_end_utc"],
            "outcome_status": d["outcome_status"], "response_language": rl, "response_words": d["response_words"],
            "notes": d["notes"] + (" " + d["extra_note"] if d.get("extra_note") else "")}
    if rl == "ru" or ws.cell(r, col["prompt_language"]).value == "ru":
        vals["translation_method"] = "none (scorer Zhuoheng Li reads Russian)"
    if d["turns"] > 2:
        vals["prompt_turns"] = d.get("prompt_turns_sent", ws.cell(r, col["prompt_turns"]).value)
    for k, v in vals.items(): ws.cell(r, col[k], v)
    sheet.cell(srow[d["run_id"]], 7, d["outcome_status"]); n += 1
wb.save(sys.argv[1]); print("filled", n)
