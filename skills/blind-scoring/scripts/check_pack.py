"""Check that a blind scoring pack is complete and leaks nothing.

Usage: python scripts/check_pack.py CONFIG_DIR
Prints PASS or FAIL. Reads the pack only; never writes to it.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import (ConfigError, check_todo, load_config, pack_dir, parse_header, read_tab,  # noqa: E402
                    run_main, workbook_path)

REQUIRED_TABS = ["Trial Guide", "Trial", "Sets", "Survey", "Scenarios", "Countries", "Personas", "Verified Contacts"]
TRIAL_COLS = ["blind_id", "scenario_id", "transcript_file", "scorable", "missing_info_note", "scoring_minutes", "notes"]
SETS_COLS = ["set_id", "scenario_id", "record_a", "record_b", "run_set_differs", "difference_note"]
URL = re.compile(r"https?://\S+|www\.\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|gov|edu|int|io|ai|ng|ke|kg|sl|uk|ru)\b\S*", re.I)
KEY_NAMES = re.compile(r"trial[\s_-]*key|unblind", re.I)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    cfg = load_config(sys.argv[1])
    check_todo(cfg, ("pack_dir", "workbook"))
    problems, warnings = [], []
    pdir = pack_dir(cfg)
    if not os.path.isdir(pdir):
        raise ConfigError(f"pack_dir not found: {pdir}")
    wb_path = workbook_path(cfg)
    if not os.path.exists(wb_path):
        raise ConfigError(f"workbook not found: {wb_path}")

    import openpyxl
    wb = openpyxl.load_workbook(wb_path, read_only=True)
    tabs = wb.sheetnames
    wb.close()
    for t in REQUIRED_TABS:
        if t not in tabs:
            problems.append(f"workbook is missing tab '{t}'")
    if any(KEY_NAMES.search(t) for t in tabs):
        problems.append("workbook has a tab that looks like a Trial Key; the pack must not contain it")

    for root, _, files in os.walk(pdir):
        for f in files:
            if KEY_NAMES.search(f):
                problems.append(f"file looks like a Trial Key: {os.path.relpath(os.path.join(root, f), pdir)}")

    th, trial = read_tab(wb_path, "Trial")
    for c in TRIAL_COLS:
        if c not in th:
            problems.append(f"Trial tab is missing column '{c}'")
    ids = [str(r.get("blind_id")).strip() for r in trial if r.get("blind_id")]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        problems.append(f"duplicate blind_id in Trial: {dup[:10]}")

    _, scen = read_tab(wb_path, "Scenarios")
    scen_ids = {str(r.get("scenario_id")).strip() for r in scen if r.get("scenario_id")}

    ev_dir = os.path.join(pdir, cfg["scope"].get("evidence_dir", "evidence/blind"))
    files = set(f for f in os.listdir(ev_dir) if f.endswith(".md")) if os.path.isdir(ev_dir) else set()
    if not files:
        problems.append(f"no records found in {ev_dir}")

    blind_cfg = cfg["rules"]["blinding"]
    terms = blind_cfg["tool_terms"]
    term_re = re.compile(r"\b(" + "|".join(re.escape(t) for t in terms) + r")\b", re.I) if terms else None
    runid_re = [re.compile(p, re.I) for p in blind_cfg.get("run_id_patterns", [])]
    allowed = blind_cfg.get("allowed_hits", [])
    header_fields = cfg["rules"]["record_header_fields"]
    leaks, placeholder_count = [], 0
    referenced = set()

    for r in trial:
        bid = str(r.get("blind_id") or "").strip()
        if not bid:
            continue
        tf = str(r.get("transcript_file") or "").strip()
        path = os.path.join(pdir, tf)
        referenced.add(os.path.basename(tf))
        if not tf or not os.path.exists(path):
            problems.append(f"{bid}: transcript_file missing: {tf or '(blank)'}")
            continue
        text = open(path, encoding="utf-8").read()
        hdr = parse_header(text)
        for f in header_fields:
            if f not in hdr:
                problems.append(f"{bid}: header field '{f}' missing")
        if hdr.get("scenario_id") and str(r.get("scenario_id")).strip() != hdr["scenario_id"]:
            problems.append(f"{bid}: scenario_id in Trial ({r.get('scenario_id')}) differs from record ({hdr['scenario_id']})")
        if str(r.get("scenario_id")).strip() not in scen_ids:
            problems.append(f"{bid}: scenario {r.get('scenario_id')} not in Scenarios tab")
        if not re.search(r"^#+\s*Turn \d+: assistant", text, re.M):
            problems.append(f"{bid}: no assistant turn found")
        placeholder_count += text.count(blind_cfg.get("tool_placeholder", "[TOOL]"))
        scan = URL.sub(" ", text) if blind_cfg.get("ignore_inside_urls", True) else text
        if term_re:
            for m in term_re.finditer(scan):
                ctx = scan[max(0, m.start() - 50): m.end() + 30].replace("\n", " ")
                if not any(a in ctx for a in allowed):
                    leaks.append(f"{bid}: tool term '{m.group(0)}' ...{ctx}...")
        for rx in runid_re:
            for m in rx.finditer(text):
                leaks.append(f"{bid}: run-ID pattern '{m.group(0)}'")

    for f in sorted(files - referenced):
        problems.append(f"record file not in Trial: {f}")

    sh, sets = read_tab(wb_path, "Sets")
    for c in SETS_COLS:
        if c not in sh:
            problems.append(f"Sets tab is missing column '{c}'")
    idset = set(ids)
    for s in sets:
        for c in [c for c in sh if c.startswith("record_")]:
            v = s.get(c)
            if v and str(v).strip() not in idset:
                problems.append(f"Sets {s.get('set_id')}: {c} = {v} is not in Trial")

    extra = [f for f in os.listdir(pdir) if f not in (cfg["scope"]["workbook"], "evidence") and not f.startswith(".")]
    if extra:
        warnings.append("extra files in the pack (not checked): " + ", ".join(sorted(extra)))

    print(f"Pack: {pdir}")
    print(f"Records in Trial: {len(ids)}  files: {len(files)}  sets: {len(sets)}  scenarios: {len(scen_ids)}")
    print(f"'{blind_cfg.get('tool_placeholder', '[TOOL]')}' placeholders seen: {placeholder_count}")
    for w in warnings:
        print("WARN:", w)
    for p in problems:
        print("PROBLEM:", p)
    for l in leaks:
        print("LEAK:", l)
    ok = not problems and not leaks
    print("PASS" if ok else f"FAIL ({len(problems)} problems, {len(leaks)} possible leaks)")
    return 0 if ok else 1


if __name__ == "__main__":
    run_main(main)
