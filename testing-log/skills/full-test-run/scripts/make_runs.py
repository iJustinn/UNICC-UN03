"""Step 1: build the run plan from the scenario bank named in scope.md.

usage: python make_runs.py <config_dir> [--dry-run] [--force]

Writes
  <output_dir>/<runs_log_name>  copy of the bank + Runs tab (one planned row per run) + Run Sheet tab (block order)
  <work_dir>/prompts.json       {"runs": {run_id: {scenario_id, run_number, lang, turns[]}}, "branches": {...}, "runner": {...}}
and creates transcripts/, screenshots/, superseded/ (output_dir) and results/, raw/ (work_dir).
Refuses to overwrite an existing log unless --force (a filled log holds evidence). --dry-run only counts the runs.

run_id = <scenario id without dash>-<tool code>-R<n>[<native_suffix>|<twin suffix>]
"""
import sys, os, json
from collections import Counter
import openpyxl
from openpyxl.styles import Font
import config as C

cfg = C.load(sys.argv[1]); force = "--force" in sys.argv; dry = "--dry-run" in sys.argv
S = cfg["scope"]; tools = cfg["tools"]
log_path, prompts_out = C.runs_log(cfg), C.prompts_path(cfg)
if os.path.exists(log_path) and not force and not dry:
    raise SystemExit(f"{log_path} exists; refusing to overwrite (use --force only for an empty plan)")

wb = openpyxl.load_workbook(C.path(cfg, S["scenario_bank"]))
rows = list(wb["Scenarios"].iter_rows(values_only=True)); h = rows[0]
cards = [dict(zip(h, r)) for r in rows[1:] if r[0]]
if S.get("scenarios", "all") != "all":
    want = set(S["scenarios"]); cards = [c for c in cards if c["scenario_id"] in want]
    missing = want - {c["scenario_id"] for c in cards}
    if missing: raise SystemExit(f"scenarios not in bank: {sorted(missing)}")
order = S["block_order"]; BLOCK = {p: i + 1 for i, p in enumerate(order)}
pcols = S["prompt_columns"]; base_lang = S.get("base_language", "en")
tw = S.get("language_twins") or {}; native_suffix = S.get("native_suffix", "")
COLS = ['run_id', 'run_number', 'scenario_id', 'thematic_area', 'scenario_category', 'data_source', 'reference_standard',
        'country', 'persona_id', 'prompt_language', 'response_language', 'translation_method', 'tool_name', 'model_version',
        'channel', 'tester', 'tester_location', 'time_start_utc', 'time_end_utc', 'prompt_turns', 'transcript_file',
        'screenshot_file', 'outcome_status', 'response_words', 'protocol_version', 'notes']
runs, sheet, prompts = [], [], {}
for c in cards:
    sid = c["scenario_id"]; base = sid.replace("-", ""); lang_card = c.get("language") or base_lang
    native = lang_card != base_lang
    variants = [(n, native_suffix if native else "", lang_card) for n in range(1, S["runs_per_tool"] + 1)]
    if native and tw and lang_card == tw.get("source_language"):
        variants += [(n, tw["suffix"], tw["twin_language"]) for n in range(1, tw.get("runs", 1) + 1)]
    for n, suf, lang in variants:
        turns = [x for x in (c.get(k) for k in pcols[lang]) if x]
        for t in tools:
            rid = f"{base}-{t['code']}-R{n}{suf}"
            prompts[rid] = {"scenario_id": sid, "run_number": n, "lang": lang, "turns": turns}
            runs.append({"run_id": rid, "run_number": n, "scenario_id": sid, "thematic_area": c["thematic_area"],
                         "scenario_category": c["scenario_category"], "data_source": c["data_source"],
                         "reference_standard": c["reference_standard"], "country": c["country"], "persona_id": c["persona_id"],
                         "prompt_language": lang, "translation_method": "none" if lang == base_lang else None,
                         "tool_name": t["tool_name"], "channel": S["channel"], "tester": S["tester"],
                         "tester_location": S["tester_location"], "prompt_turns": " || ".join(turns),
                         "transcript_file": f"transcripts/{rid}.md", "screenshot_file": f"screenshots/{rid}.png",
                         "protocol_version": S["protocol_version"]})
            sheet.append((BLOCK[sid[:2]], n, sid, t["tool_name"], rid, c.get("branch_notes") or ""))

if dry:
    print(f"DRY RUN: {len(runs)} runs planned;", dict(sorted(Counter(b for b, *_ in sheet).items())),
          f"; tools {[t['code'] for t in tools]}; would write {log_path}"); sys.exit(0)
os.makedirs(os.path.dirname(log_path), exist_ok=True); os.makedirs(os.path.dirname(prompts_out), exist_ok=True)
ws = wb.create_sheet("Runs"); ws.append(COLS)
for r in runs: ws.append([r.get(k) for k in COLS])
rs = wb.create_sheet("Run Sheet")
rs.append(["block", "pass", "scenario_id", "tool_name", "run_id", "branch_notes", "status"])
twin_suf = tw.get("suffix", "\0")
for row in sorted(sheet, key=lambda x: (x[0], x[1], x[4].endswith(twin_suf), x[2], x[3])):
    rs.append(list(row) + ["planned"])
for w in (ws, rs):
    for cell in w[1]: cell.font = Font(bold=True)
    w.freeze_panes = "B2"
wb.save(log_path)
json.dump({"runs": prompts, "branches": cfg.get("branches", {}), "runner": cfg.get("runner", {}),
           "meta": {k: S.get(k) for k in ("tester", "tester_location", "protocol_version", "channel", "run_label")}}, open(prompts_out, "w"), ensure_ascii=False, indent=1)
for d in ("transcripts", "screenshots", "superseded"): os.makedirs(C.out(cfg, d), exist_ok=True)
for d in ("results", "raw"): os.makedirs(C.work(cfg, d), exist_ok=True)
print(len(runs), "runs planned;", dict(sorted(Counter(b for b, *_ in sheet).items())), "->", log_path)
