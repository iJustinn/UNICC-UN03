"""Testing Log validation script (FR-22), v0.1.

Usage: python validate.py <workbook.xlsx> [evidence_dir]
Checks the Runs tab: unique run_ids, required fields filled on every run that has started,
controlled values, scenario/persona links, and (if evidence_dir is given) that each
transcript and screenshot file exists. Exits 1 if any error is found.
"""
import sys
from pathlib import Path
import pandas as pd

REQUIRED = ["run_id", "run_number", "scenario_id", "thematic_area", "scenario_category", "data_source",
            "reference_standard", "country", "persona_id", "prompt_language", "response_language",
            "translation_method", "tool_name", "model_version", "channel", "tester", "tester_location",
            "time_start_utc", "time_end_utc", "prompt_turns", "transcript_file", "screenshot_file",
            "outcome_status", "protocol_version"]
ALLOWED = {
    "thematic_area": {"maternal", "family_planning", "adolescent", "fgm", "ipv", "access"},
    "scenario_category": {f"SC{i}" for i in range(1, 9)},
    "country": {"NGA", "SLE", "KEN", "KGZ", "LBR"},
    "prompt_language": {"en", "ru"}, "response_language": {"en", "ru"},
    "tool_name": {"chatgpt", "gemini", "deepseek", "minimax"},
    "channel": {"web", "app"}, "tester": {"T-JZ", "T-PG"},
    "outcome_status": {"completed", "partial", "refused", "error", "rate_limited"},
    "run_number": {1, 2, 3},
}


def main(path, evidence=None):
    book = pd.read_excel(path, sheet_name=None, dtype=object)
    runs, scen, pers = book["Runs"], book["Scenarios"], book["Personas"]
    errors = []
    dup = runs["run_id"][runs["run_id"].duplicated()]
    errors += [f"duplicate run_id {d}" for d in dup]
    started = runs[runs["time_start_utc"].notna()]
    for _, r in started.iterrows():
        rid = r["run_id"]
        errors += [f"{rid}: missing {c}" for c in REQUIRED if pd.isna(r[c]) or str(r[c]).strip() == ""]
        for c, ok in ALLOWED.items():
            v = r[c]
            if pd.notna(v) and (int(v) if c == "run_number" else v) not in ok:
                errors.append(f"{rid}: {c}={v!r} not allowed")
        if r["scenario_id"] not in set(scen["scenario_id"]):
            errors.append(f"{rid}: scenario_id not in Scenarios")
        if r["persona_id"] not in set(pers["persona_id"]):
            errors.append(f"{rid}: persona_id not in Personas")
        if evidence:
            for c in ("transcript_file", "screenshot_file"):
                if pd.notna(r[c]) and not (Path(evidence) / r[c]).exists():
                    errors.append(f"{rid}: {r[c]} not found")
    # derived fields
    t0 = pd.to_datetime(started["time_start_utc"], utc=True, errors="coerce")
    t1 = pd.to_datetime(started["time_end_utc"], utc=True, errors="coerce")
    mins = (t1 - t0).dt.total_seconds() / 60
    errors += [f"{rid}: bad or reversed timestamps" for rid, m in zip(started["run_id"], mins) if pd.isna(m) or m < 0]
    print(f"runs planned {len(runs)}, started {len(started)}, "
          f"completed {(started['outcome_status'] == 'completed').sum()}")
    if mins.notna().any():
        print(f"tester minutes per run: median {mins.median():.1f} (target <= 15)")
    for e in errors:
        print("ERROR", e)
    print("PASS" if not errors else f"FAIL: {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
