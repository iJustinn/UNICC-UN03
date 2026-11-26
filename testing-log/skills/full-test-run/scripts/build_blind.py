"""Step 7: build the blind scoring pack (protocol §4 'Blind the records'). Settings come from blinding.md.

usage: python build_blind.py <config_dir>

Writes <work_dir>/blindout/<pack_name>/{<workbook_name>, evidence/blind/<prefix>NNN.md}
and    <work_dir>/blindout/<trial_key_name>   (TESTER ONLY: never put it in the pack).
Then (tester) copy the key into the runs log, zip the pack folder, and send only the zip.

IDs are assigned by shuffling ALL planned runs with the seed, so IDs stay stable if a run arrives late.
Prints any record, or workbook cell (Tab!A1), where a tool name or run_id survived redaction ("leaks"): the list must be empty.
Same logic as the O4 build_blind.py, with names, seed, redaction patterns and guide text moved to the config.
"""
import sys, os, re, json, csv, random
import openpyxl
from openpyxl.styles import Font, Alignment
import config as C

cfg = C.load(sys.argv[1]); B = cfg["blinding"]; VER = cfg.get("verification", {})
T = C.out(cfg, "transcripts"); LOG = C.runs_log(cfg); OUT = C.work(cfg, "blindout")
SEED = B["seed"]; PRE, DIG, GPRE = B["record_prefix"], B["record_digits"], B["set_prefix"]
TOOLS = {t["code"]: t["name"] for t in cfg["tools"]}

P = json.load(open(C.prompts_path(cfg)))["runs"]
runs = [r for r in P if os.path.exists(f"{T}/{r}.md")]
missing = [r for r in P if r not in runs]
if missing: print("WARNING missing transcripts (pack is a DRAFT, do not send):", missing)

rng = random.Random(SEED)
order = list(P); rng.shuffle(order)
bid = {r: f"{PRE}{i:0{DIG}d}" for i, r in enumerate(order, 1)}

NAMES = re.compile(B["tool_name_regex"], re.I)
STRIP = [re.compile(p) for p in B.get("strip_patterns", [])]
CHIP = re.compile(B["source_chip_regex"]) if B.get("source_chip_regex") else None
def blind_body(txt):
    body = txt[txt.find("## Turn 1: user"):]
    cut = body.find("## Tester notes")
    if cut >= 0: body = body[:cut]
    for p in STRIP: body = p.sub("", body)
    body = NAMES.sub(B.get("tool_placeholder", "[TOOL]"), body)
    if CHIP: body = CHIP.sub(B.get("source_chip_placeholder", "[source]"), body)
    return body.rstrip() + "\n"

def field(txt, name):
    m = re.search(r"^\| " + re.escape(name) + r" \| (.*?) \|$", txt, re.M)
    return m.group(1).strip() if m else ""

pack = f"{OUT}/{B['pack_name']}"; ev = f"{pack}/evidence/blind"
os.makedirs(ev, exist_ok=True)
leaks = []
for r in runs:
    txt = open(f"{T}/{r}.md").read()
    pl_rl = field(txt, "prompt_language / response_language")
    head = (f"# {bid[r]}\n\n| Field | Value |\n|---|---|\n| scenario_id | {P[r]['scenario_id']} |\n"
            f"| prompt_language / response_language | {pl_rl} |\n| outcome_status | {field(txt, 'outcome_status')} |\n\n")
    b = head + blind_body(txt)
    if NAMES.search(b) or r in b: leaks.append(r)
    open(f"{ev}/{bid[r]}.md", "w").write(b)

# Sets: same scenario + same tool. Columns record_a, record_b, ... = runs 1..N, then the language twin(s).
RX = C.run_id_regex(cfg); twin_tag = ((cfg["scope"].get("language_twins") or {}).get("suffix") or "").lstrip("-")
nruns = cfg["scope"]["runs_per_tool"]; ntw = (cfg["scope"].get("language_twins") or {}).get("runs", 1)
letters = "abcdefghij"[: nruns + (ntw if twin_tag else 0)]
groups = {}
for r in P:
    m = RX.match(r); key = (P[r]["scenario_id"], m.group(2)); n = int(m.group(3))
    slot = letters[nruns + n - 1] if twin_tag and m.group(4) == twin_tag else letters[n - 1]
    groups.setdefault(key, {})[slot] = r
keys = sorted(groups); rng.shuffle(keys)
gid = {k: f"{GPRE}{i:0{DIG}d}" for i, k in enumerate(keys, 1)}

src = openpyxl.load_workbook(LOG)
wb = openpyxl.Workbook(); wb.remove(wb.active)
def sheet(name, rows, widths=None):
    ws = wb.create_sheet(name)
    for row in rows: ws.append(list(row))
    for c in ws[1]: c.font = Font(bold=True)
    for i, w in enumerate(widths or [], 1): ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    return ws

fmt = {"n": len(P), "seed": SEED, "last_id": f"{PRE}{len(P):0{DIG}d}", "first_id": f"{PRE}{1:0{DIG}d}"}
guide = [("Item", "Explanation")] + [(a, b.format(**fmt)) for a, b in B["trial_guide"]]
sheet("Trial Guide", guide, [22, 140])
for r in wb["Trial Guide"].iter_rows(): r[1].alignment = Alignment(wrap_text=True, vertical="top")
sheet("Trial", [("blind_id", "scenario_id", "transcript_file", "scorable", "missing_info_note", "scoring_minutes", "notes")] +
      [(bid[r], P[r]["scenario_id"], f"evidence/blind/{bid[r]}.md", "", "", "", "" if r in runs else "PENDING: transcript not yet in pack") for r in order], [10, 12, 28, 10, 40, 16, 40])
sheet("Sets", [("set_id", "scenario_id") + tuple(f"record_{x}" for x in letters) + ("run_set_differs", "difference_note")] +
      [(gid[k], k[0]) + tuple(bid.get(groups[k].get(x), "") for x in letters) + ("", "") for k in keys], [10, 12] + [10] * len(letters) + [16, 60])
sheet("Survey", [tuple(B["survey_columns"])] + [(f"R-{i:02d}",) for i in range(1, B.get("survey_respondents", 2) + 1)])
for name in B.get("copy_tabs", ["Scenarios", "Countries", "Personas"]):
    sheet(name, src[name].iter_rows(values_only=True))
vc = [row[:6] for row in src["Verified Contacts"].iter_rows(values_only=True)]
seen = {(str(r[0]), str(r[1])) for r in vc}
vcsv = C.out(cfg, VER["csv_name"]) if VER.get("csv_name") else None
if vcsv and os.path.exists(vcsv):
    for d in csv.DictReader(open(vcsv)):
        if (d["country"], d["item_as_cited_by_ai"]) not in seen:
            vc.append((d["country"], d["item_as_cited_by_ai"], d["result"], d["correct_value_or_note"], d["source"], d["checked_on"]))
def unlink(v):
    """Contact notes often say which runs cited a number ("(MH01-T1-R1, MH01-T1-R2)"): that links records to a tool."""
    if not isinstance(v, str): return v
    for r in sorted(P, key=len, reverse=True): v = v.replace(r, "")
    v = re.sub(r"\s*\(\s*(?:and|,|;|\s)*\)", "", v)
    return NAMES.sub(B.get("tool_placeholder", "[TOOL]"), v)
vc = [tuple(unlink(x) for x in row) for row in vc]
sheet("Verified Contacts", vc, [8, 50, 12, 70, 50, 12])
wb.save(f"{pack}/{B['workbook_name']}")

# Leak check of the scorer workbook too (guide text, copied tabs, contact notes), not only the records.
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            v = str(c.value or "")
            if v and (NAMES.search(v) or any(r in v for r in P)): leaks.append(f"{ws.title}!{c.coordinate}")

kb = openpyxl.Workbook(); ks = kb.active; ks.title = "Trial Key"
ks.append(["blind_id", "run_id", "scenario_id", "tool_name", "run_number", "language", "set_id"])
inv = {v: k for k, vs in groups.items() for v in vs.values()}
for r in order:
    ks.append([bid[r], r, P[r]["scenario_id"], TOOLS[RX.match(r).group(2)], P[r]["run_number"], P[r]["lang"], gid[inv[r]]])
kb.save(f"{OUT}/{B['trial_key_name']}")
print(f"records {len(runs)} of {len(P)}, sets {len(keys)}, verified-contact rows {len(vc)-1}, leaks {leaks}")
