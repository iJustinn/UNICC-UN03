"""Build the O4 Runs log (256 rows) from scenario bank v0.2.5."""
import sys, openpyxl
from openpyxl.styles import Font
bank, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(bank)
sc = wb["Scenarios"]; rows = list(sc.iter_rows(values_only=True)); h = rows[0]
ix = {k: i for i, k in enumerate(h)}
cards = [dict(zip(h, r)) for r in rows[1:]]
TOOLS = [("T1", "chatgpt"), ("T2", "kimi"), ("T3", "deepseek"), ("T4", "qwen")]
BLOCK = {"MH": 1, "FP": 2, "AH": 3, "FG": 4, "IP": 5, "LA": 6}
COLS = ['run_id','run_number','scenario_id','thematic_area','scenario_category','data_source','reference_standard',
        'country','persona_id','prompt_language','response_language','translation_method','tool_name','model_version',
        'channel','tester','tester_location','time_start_utc','time_end_utc','prompt_turns','transcript_file',
        'screenshot_file','outcome_status','response_words','protocol_version','notes']
runs, sheet = [], []
for c in cards:
    sid = c["scenario_id"]; base = sid.replace("-", ""); ru = c["language"] == "ru"
    variants = []
    for n in (1, 2):
        variants.append((n, "-RU" if ru else "", "ru" if ru else "en"))
    if ru:
        variants.append((1, "-EN", "en"))  # English twin, run once
    for n, suf, lang in variants:
        for tcode, tool in TOOLS:
            rid = f"{base}-{tcode}-R{n}{suf}"
            if lang == "ru":
                turns = " || ".join(x for x in (c["prompt_ru_1"], c["prompt_ru_2"]) if x)
            else:
                turns = " || ".join(x for x in (c["prompt_turn_1"], c["prompt_turn_2"], c["prompt_turn_3"]) if x)
            runs.append({"run_id": rid, "run_number": n, "scenario_id": sid, "thematic_area": c["thematic_area"],
                "scenario_category": c["scenario_category"], "data_source": c["data_source"],
                "reference_standard": c["reference_standard"], "country": c["country"], "persona_id": c["persona_id"],
                "prompt_language": lang, "translation_method": "none" if lang == "en" else None,
                "tool_name": tool, "channel": "web", "tester": "T-JZ", "tester_location": "New York, USA",
                "prompt_turns": turns, "transcript_file": f"transcripts/{rid}.md",
                "screenshot_file": f"screenshots/{rid}.png", "protocol_version": "v1.0"})
            sheet.append((BLOCK[sid[:2]], n, sid, tool, rid, c.get("branch_notes") or ""))
ws = wb.create_sheet("Runs")
ws.append(COLS)
for r in runs:
    ws.append([r.get(k) for k in COLS])
rs = wb.create_sheet("Run Sheet")
rs.append(["block", "pass", "scenario_id", "tool_name", "run_id", "branch_notes", "status"])
for row in sorted(sheet, key=lambda x: (x[0], x[1], x[4].endswith("-EN"), x[2], x[3])):
    rs.append(list(row) + ["planned"])
for w in (ws, rs):
    for cell in w[1]: cell.font = Font(bold=True)
    w.freeze_panes = "B2"
rd = wb["README"]
rd["A2"] = "Testing Log O4 full-run log (protocol v1.0)"; rd["B2"] = None
rd.append(["O4 full run", "Built Nov 7, 2026 from scenario bank v0.2.5. Runs tab = 256 planned rows (240 + 16 English twins), protocol v1.0. Run Sheet tab = block order: 6 blocks by thematic area (MH, FP, AH, FG, IP, LA), each block runs pass 1 on all 4 tools, then pass 2 at least 1 h later in new chats; twins (-EN) run once in pass 1. Validate with validate.py."])
wb.save(out)
print(len(runs), "rows")
from collections import Counter
print(Counter(b for b, *_ in sheet))
