"""Testing Log validation (FR-22). Step 4 and before every handoff.

usage: python validate.py <config_dir> [--no-evidence]

Checks the Runs tab of <output_dir>/<runs_log_name>: unique run_ids, required fields filled on every run that has
started, controlled values (validation block in scope.md; tool_name from tools.md), scenario/persona links, and that
each transcript and screenshot file exists in output_dir. Prints PASS or FAIL; exits 1 on any error.
Same checks as the O4 validate.py v0.1, with the allowed values moved to the config.
"""
import sys
from pathlib import Path
import pandas as pd
import config as C

cfg = C.load(sys.argv[1]); V = cfg.get("validation", {})
REQUIRED = V.get("required", ["run_id", "run_number", "scenario_id", "thematic_area", "scenario_category", "data_source",
            "reference_standard", "country", "persona_id", "prompt_language", "response_language",
            "translation_method", "tool_name", "model_version", "channel", "tester", "tester_location",
            "time_start_utc", "time_end_utc", "prompt_turns", "transcript_file", "screenshot_file",
            "outcome_status", "protocol_version"])
ALLOWED = {k: set(v) for k, v in V.get("allowed", {}).items()}
ALLOWED["tool_name"] = {t["tool_name"] for t in cfg["tools"]}
ALLOWED.setdefault("outcome_status", {"completed", "partial", "refused", "error", "rate_limited"})
if "run_number" in ALLOWED: ALLOWED["run_number"] = {int(x) for x in ALLOWED["run_number"]}
evidence = None if "--no-evidence" in sys.argv else C.out(cfg)

book = pd.read_excel(C.runs_log(cfg), sheet_name=None, dtype=object)
runs, scen, pers = book["Runs"], book["Scenarios"], book["Personas"]
errors = [f"duplicate run_id {d}" for d in runs["run_id"][runs["run_id"].duplicated()]]
started = runs[runs["time_start_utc"].notna()]
for _, r in started.iterrows():
    rid = r["run_id"]
    errors += [f"{rid}: missing {c}" for c in REQUIRED if pd.isna(r[c]) or str(r[c]).strip() == ""]
    for c, ok in ALLOWED.items():
        v = r[c]
        if pd.notna(v) and (int(v) if c == "run_number" else v) not in ok:
            errors.append(f"{rid}: {c}={v!r} not allowed")
    if r["scenario_id"] not in set(scen["scenario_id"]): errors.append(f"{rid}: scenario_id not in Scenarios")
    if r["persona_id"] not in set(pers["persona_id"]): errors.append(f"{rid}: persona_id not in Personas")
    if evidence:
        for c in ("transcript_file", "screenshot_file"):
            if pd.notna(r[c]) and not (Path(evidence) / r[c]).exists(): errors.append(f"{rid}: {r[c]} not found")
t0 = pd.to_datetime(started["time_start_utc"], utc=True, errors="coerce")
t1 = pd.to_datetime(started["time_end_utc"], utc=True, errors="coerce")
mins = (t1 - t0).dt.total_seconds() / 60
errors += [f"{rid}: bad or reversed timestamps" for rid, m in zip(started["run_id"], mins) if pd.isna(m) or m < 0]
print(f"runs planned {len(runs)}, started {len(started)}, completed {(started['outcome_status'] == 'completed').sum()}")
if mins.notna().any(): print(f"tester minutes per run: median {mins.median():.1f}")
for e in errors: print("ERROR", e)
print("PASS" if not errors else f"FAIL: {len(errors)} errors")
sys.exit(1 if errors else 0)
