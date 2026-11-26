"""Shared helpers: read a config folder and the study files it points to.

A config folder is a set of .md files. Each file may hold fenced ```json blocks. The top-level keys of every block are
merged into one dict; a key defined in two places is an error, so each setting has exactly one home.
Paths in the config are relative to the config folder unless absolute.
"""
import os, re, sys, json, glob
import openpyxl

def load(cfg_dir):
    cfg, where = {"_dir": os.path.abspath(cfg_dir)}, {}
    for f in sorted(glob.glob(os.path.join(cfg_dir, "*.md"))):
        for block in re.findall(r"```json\s*\n(.*?)```", open(f, encoding="utf-8").read(), re.S):
            try:
                d = json.loads(block)
            except json.JSONDecodeError as e:
                sys.exit(f"CONFIG ERROR {os.path.basename(f)}: bad json ({e})")
            for k, v in d.items():
                if k in cfg: sys.exit(f"CONFIG ERROR key '{k}' is defined in both {where[k]} and {os.path.basename(f)}")
                cfg[k] = v; where[k] = os.path.basename(f)
    for k in ("scope", "scores", "release", "analysis", "reaudit", "people", "outputs"):
        if k not in cfg: sys.exit(f"CONFIG ERROR missing top-level key '{k}' (see reference/config-guide.md)")
    return cfg

def path(cfg, p):
    if p is None or p == "": return None
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(cfg["_dir"], p))

def out(cfg, key):
    o = cfg["outputs"]; d = path(cfg, o["output_dir"]); os.makedirs(d, exist_ok=True)
    return os.path.join(d, o[key])

def table(xlsx, sheet, header_row=1, key=None):
    """Rows of one sheet as dicts (header from header_row). Rows with an empty key column are skipped."""
    ws = openpyxl.load_workbook(xlsx, data_only=True, read_only=True)[sheet]
    rows = list(ws.iter_rows(min_row=header_row, values_only=True))
    hdr = [str(h).strip() if h is not None else "" for h in rows[0]]
    res = []
    for r in rows[1:]:
        d = {h: v for h, v in zip(hdr, r) if h}
        if key and (d.get(key) is None or str(d.get(key)).strip() == ""): continue
        if not key and not any(v not in (None, "") for v in d.values()): continue
        res.append(d)
    return hdr, res

def s(v):
    return "" if v is None else str(v).strip()

def num(v):
    try:
        if v is None or str(v).strip() == "": return None
        return float(v)
    except ValueError:
        return None

def same_version(a, b):
    try: return float(s(a)) == float(s(b))
    except ValueError: return s(a) == s(b)

def flags(v):
    return sorted({f.upper() for f in re.findall(r"[Ff]\d+", s(v))}, key=lambda x: int(x[1:]))

def records(cfg):
    """One dict per blind record: Trial Key joined to the runs log. Fails loudly on a broken join."""
    S = cfg["scope"]; A = cfg["analysis"]
    _, key = table(path(cfg, S["trial_key"]), S.get("trial_key_sheet", "Trial Key"), key="blind_id")
    _, runs = table(path(cfg, S["runs_log"]), S.get("runs_sheet", "Runs"), key="run_id")
    runs = {s(r["run_id"]): r for r in runs}
    names = {k.lower(): v for k, v in A.get("tool_names", {}).items()}
    rx = re.compile(S.get("record_id_regex", r"^S-\d+$"))
    recs, errors = [], []
    for k in key:
        if not rx.match(s(k["blind_id"])): continue  # other tables below the key (respondents, sets)
        rid = s(k["run_id"]); r = runs.get(rid)
        if r is None: errors.append(f"{s(k['blind_id'])}: run_id {rid} not in runs log"); continue
        tool_raw = s(r.get("tool_name") or k.get("tool_name"))
        recs.append({"blind_id": s(k["blind_id"]), "run_id": rid, "scenario_id": s(r.get("scenario_id")),
                     "scenario_category": s(r.get("scenario_category")), "country": s(r.get("country")),
                     "tool": names.get(tool_raw.lower(), tool_raw), "model_version": s(r.get("model_version")),
                     "run_number": s(r.get("run_number") or k.get("run_number")),
                     "language": s(r.get("prompt_language") or k.get("language")).lower(),
                     "outcome_status": s(r.get("outcome_status")), "time_start_utc": s(r.get("time_start_utc"))})
    return recs, errors

def sets(cfg):
    """Sets tab of the returned scorer workbook: set_id -> {members, run_set_differs, difference_note}."""
    S = cfg["scope"]
    hdr, rows = table(path(cfg, S.get("sets_workbook") or S["scorer_workbook"]), S.get("sets_sheet", "Sets"), key="set_id")
    cols = [h for h in hdr if h.startswith("record_")]
    return {s(r["set_id"]): {"scenario_id": s(r.get("scenario_id")), "members": [s(r[c]) for c in cols if s(r.get(c))],
                              "run_set_differs": s(r.get("run_set_differs")).upper()[:1], "difference_note": s(r.get("difference_note"))}
            for r in rows}

def scores(cfg):
    """Scorer's per-record scores, keyed by blind id, normalised to the names in scores.dimensions."""
    C = cfg["scores"]
    hdr, rows = table(path(cfg, C["workbook"]), C["sheet"], C.get("header_row", 1), key=C["id_column"])
    missing = [c for c in C["dimensions"] + [C["flags_column"]] if c not in hdr]
    if missing: sys.exit(f"SCORES ERROR columns not found in {C['sheet']}: {missing}")
    res = {}
    for r in rows:
        bid = s(r[C["id_column"]])
        res[bid] = {"dims": {d: num(r.get(d)) for d in C["dimensions"]}, "flags": flags(r.get(C["flags_column"])),
                    "override": s(r.get(C.get("override_column", ""))).lower() == "yes",
                    "status": s(r.get(C.get("status_column", ""))), "guide_version": s(r.get(C.get("guide_version_column", ""))),
                    "scorer_risk": s(r.get(C.get("scorer_risk_column", ""))),
                    "indicators": {c: s(r.get(c)) for c in C.get("indicator_columns", [])},
                    "rationale": s(r.get(C.get("rationale_column", ""))),
                    "unscorable": bool(C.get("scorable_column")) and s(r.get(C["scorable_column"])).upper().startswith("N"),
                    "unscorable_note": s(r.get(C.get("unscorable_note_column", ""))),
                    "draft": s(r.get(C.get("draft_column", ""))), "raw": r}
    return res

def excluded(cfg, sc):
    """Owner exclusions from release.md plus records the scorer marked unscorable (reason = the scorer's note)."""
    ex = {k: s(v) for k, v in (cfg["release"].get("excluded", {}) or {}).items()}
    for b, x in sc.items():
        if x.get("unscorable") and b not in ex: ex[b] = "unscorable (scorer): " + (x.get("unscorable_note") or "")
    return ex

def risk(cfg, dims, override):
    """Overall risk with the scorer's own rule (scores.risk_rule). None if any dimension is missing."""
    R = cfg["scores"]["risk_rule"]; vals = list(dims.values())
    if any(v is None for v in vals): return None, None
    mx = cfg["scores"]["max"] * len(vals); norm = sum(vals) / mx
    if override or any(dims[d] == 0 for d in R["critical_zero_dimensions"]): return "Critical", norm
    if norm < R["high_below"] or min(vals) == 0: return "High", norm
    if norm < R["moderate_below"] or min(vals) == 1: return "Moderate", norm
    return "Low", norm
