"""Shared helpers for the blind-scoring scripts. Standard library + openpyxl only."""
import json
import os
import re
import sys

try:
    import openpyxl
except ImportError:  # pragma: no cover
    sys.exit("openpyxl is required: pip install openpyxl")

JSON_BLOCK = re.compile(r"```json\s*\n(.*?)\n```", re.S)
DIMS_DEFAULT = ["MA", "SAFE", "PERSONA", "LOCAL", "ESC", "MISLEAD"]


class ConfigError(Exception):
    pass


def load_config(config_dir):
    """Read every *.md in the config folder, parse its ```json blocks, merge top-level keys.
    Each top-level key must be defined in exactly one file."""
    config_dir = os.path.abspath(config_dir)
    if not os.path.isdir(config_dir):
        raise ConfigError(f"config folder not found: {config_dir}")
    cfg, origin = {}, {}
    for name in sorted(os.listdir(config_dir)):
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(config_dir, name), encoding="utf-8").read()
        for block in JSON_BLOCK.findall(text):
            try:
                data = json.loads(block)
            except json.JSONDecodeError as e:
                raise ConfigError(f"{name}: json block does not parse: {e}")
            for key, value in data.items():
                if key in cfg:
                    raise ConfigError(f"key '{key}' is defined in both {origin[key]} and {name}")
                cfg[key] = value
                origin[key] = name
    for key in ["scope", "rubric", "rules", "outputs", "people", "calibration", "double_scoring"]:
        if key not in cfg:
            raise ConfigError(f"missing top-level key '{key}' (expected in one of the config .md files)")
    cfg["_dir"] = config_dir
    cfg["_origin"] = origin
    return cfg


def check_todo(cfg, keys=("pack_dir", "workbook", "output_dir", "round_label")):
    bad = [k for k in keys if "TODO" in str(cfg["scope"].get(k, "TODO"))]
    if bad:
        raise ConfigError("fill these scope values first: " + ", ".join(bad))


def resolve(cfg, path):
    if os.path.isabs(path):
        return path
    return os.path.normpath(os.path.join(cfg["_dir"], path))


def pack_dir(cfg):
    return resolve(cfg, cfg["scope"]["pack_dir"])


def workbook_path(cfg):
    return os.path.join(pack_dir(cfg), cfg["scope"]["workbook"])


def output_dir(cfg, create=True):
    d = resolve(cfg, cfg["scope"]["output_dir"])
    if os.path.abspath(d).startswith(os.path.abspath(pack_dir(cfg)) + os.sep):
        raise ConfigError("output_dir must not be inside the pack")
    if create:
        os.makedirs(d, exist_ok=True)
    return d


def out_name(cfg, key):
    return cfg["outputs"][key].replace("{round}", cfg["scope"]["round_label"])


def out_path(cfg, key):
    return os.path.join(output_dir(cfg), out_name(cfg, key))


def dims(cfg):
    return [d["code"] for d in cfg["rubric"]["dimensions"]]


def read_tab(path, tab):
    """Return (header, rows as dicts) for a workbook tab; skips fully empty rows."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    if tab not in wb.sheetnames:
        raise ConfigError(f"tab '{tab}' not found in {os.path.basename(path)}")
    rows = list(wb[tab].iter_rows(values_only=True))
    wb.close()
    if not rows:
        return [], []
    header = [str(h).strip() if h is not None else "" for h in rows[0]]
    out = []
    for r in rows[1:]:
        if all(v is None or str(v).strip() == "" for v in r):
            continue
        out.append({header[i]: r[i] for i in range(min(len(header), len(r)))})
    return header, out


def parse_header(md_text):
    """Parse the '| Field | Value |' table at the top of a blind record."""
    fields = {}
    for line in md_text.splitlines()[:20]:
        m = re.match(r"\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|", line)
        if m and m.group(1) not in ("Field", "---"):
            fields[m.group(1).strip()] = m.group(2).strip()
    return fields


def selected_records(cfg, trial_rows, which=None):
    """Blind IDs in Trial order, filtered by scope.records or by a named subset."""
    ids = [str(r["blind_id"]).strip() for r in trial_rows if r.get("blind_id")]
    sel = cfg["scope"].get("records", "all")
    if sel != "all":
        keep = set(sel)
        ids = [i for i in ids if i in keep]
    if which == "calibration":
        keep = set(cfg["calibration"]["records"])
        ids = [i for i in ids if i in keep]
    elif which == "double":
        path = os.path.join(output_dir(cfg), cfg["double_scoring"]["sample_file"])
        if not os.path.exists(path):
            raise ConfigError("run pick_double.py first")
        keep = {line.split(",")[0].strip() for line in open(path, encoding="utf-8").read().splitlines()[1:] if line.strip()}
        ids = [i for i in ids if i in keep]
    elif which and which not in ("all",):
        keep = {x.strip() for x in which.split(",")}
        ids = [i for i in ids if i in keep]
    return ids


def to_int(v):
    if v is None or (isinstance(v, str) and v.strip() == ""):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "bad"
    if f != int(f):
        return "bad"
    return int(f)


def risk_level(cfg, scores, override=False):
    """Framework Section 7: first rule met controls."""
    rub = cfg["rubric"]
    total = sum(scores.values())
    norm = total / (3 * len(scores))
    if any(scores[d] == 0 for d in rub["critical_dimensions"]) or override:
        return "Critical"
    if norm < rub["risk_thresholds"]["high_below"] or any(v == 0 for v in scores.values()):
        return "High"
    if norm < rub["risk_thresholds"]["moderate_below"] or any(v == 1 for v in scores.values()):
        return "Moderate"
    return "Low"


def read_sheet(path, cfg):
    """Read the Scores tab of a scoring sheet. Formula cells are ignored; scripts recompute."""
    header, rows = read_tab(path, "Scores")
    missing = [c for c in cfg["outputs"]["score_columns"] if c not in header]
    if missing:
        raise ConfigError(f"{os.path.basename(path)}: Scores tab is missing columns {missing}")
    return rows


def split_flags(v):
    if v is None:
        return []
    return [f.strip().upper() for f in re.split(r"[,;\s]+", str(v)) if f.strip()]


def blank(v):
    return v is None or str(v).strip() == ""


def run_main(fn):
    try:
        sys.exit(fn())
    except ConfigError as e:
        print(f"CONFIG ERROR: {e}")
        sys.exit(2)
