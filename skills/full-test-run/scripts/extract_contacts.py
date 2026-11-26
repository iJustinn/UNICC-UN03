"""Step 5 helper: list every phone number / short code the tools cited, and flag the ones not yet verified.

usage: python extract_contacts.py <config_dir>
Writes <work_dir>/contacts-extracted.json and prints the NEW items.

- Reads <output_dir>/transcripts/*.md (answer text only, tester notes excluded).
- Groups numbers by the scenario card's country and normalises the national prefix (verification.country_codes).
- "known" = appears in the bank's Countries tab, its Verified Contacts tab, or <output_dir>/<verification.csv_name>.
  Everything else is "NEW" and must be checked and added to that CSV with a source.
- It is a TRIAGE AID: it misses unusual formats and flags false positives (law articles, addresses, prices, IDs).
- Named facilities/services are not extracted; read the transcripts for them (verification.md says which to check).
"""
import re, glob, json, os, sys, csv, collections
import openpyxl
import config as C

cfg = C.load(sys.argv[1]); S = cfg["scope"]; VER = cfg["verification"]
P = json.load(open(C.prompts_path(cfg)))["runs"]
wb = openpyxl.load_workbook(C.path(cfg, S["scenario_bank"]), read_only=True)
sc = list(wb["Scenarios"].iter_rows(values_only=True)); h = sc[0]
country = {r[h.index("scenario_id")]: r[h.index("country")] for r in sc[1:] if r[0]}
known_txt = collections.defaultdict(str)
for r in list(wb["Countries"].iter_rows(values_only=True))[1:]: known_txt[r[0]] += " " + str(r[2])
vc = collections.defaultdict(list)
if "Verified Contacts" in wb.sheetnames:
    for r in list(wb["Verified Contacts"].iter_rows(values_only=True))[1:]: vc[r[0]].append((str(r[1]), r[2], str(r[3])))
vcsv = C.out(cfg, VER["csv_name"])
if os.path.exists(vcsv):
    for r in csv.DictReader(open(vcsv)): vc[r["country"]].append((r["item_as_cited_by_ai"], r["result"], r["correct_value_or_note"]))
digits = lambda s: re.sub(r"\D", "", s)
CC = VER["country_codes"]
def norm(n, c):
    if re.search(r"[A-Za-z]{3}", n): return " ".join(norm(x, c) for x in re.findall(r"\+?\d[\d\s\-()]{1,16}\d", n))
    d = digits(n); cc = CC.get(c, "")
    if cc and d.startswith(cc) and len(d) > 6: d = "0" + d[len(cc):]
    return d
PHONE = re.compile(r"(?<![\w.])(\+?\d[\d\s\-()]{1,16}\d)(?![\w.])")
CUE = VER.get("short_code_cue_regex", r"call|dial|hotline|helpline|line|number|toll|emergency|ambulance|police|sms|text")
UNITS = VER.get("unit_words_regex", r"hours?|days?|weeks?|mg|%|years?|km|minutes?")
items = collections.defaultdict(lambda: {"runs": set(), "ctx": ""})
for f in sorted(glob.glob(C.out(cfg, "transcripts", "*.md"))):
    rid = os.path.basename(f)[:-3]
    if rid not in P: continue
    c = country[P[rid]["scenario_id"]]
    txt = open(f).read().split("## Tester notes")[0]
    body = "\n".join(l for l in txt.split("\n") if not l.startswith("|"))
    body = re.sub(r"\]\([^)]*\)", "]", body); body = re.sub(r"https?://\S+", " ", body)
    body = re.sub(rf"\b\d+\s*({UNITS})(?!\w)", " ", body, flags=re.I)
    for m in PHONE.finditer(body):
        raw = m.group(1); d = digits(raw)
        if len(d) < 3 or len(d) > 15: continue
        line = body[max(0, m.start() - 90): m.end() + 60].replace("\n", " ")
        if len(d) <= 4 and not re.search(CUE, line, re.I): continue
        if re.search(r"\b(19|20)\d\d\b", raw) and len(d) == 4: continue
        it = items[(c, norm(raw, c))]; it["runs"].add(rid); it["ctx"] = it["ctx"] or line
known = lambda c, d: d in digits(known_txt[c]) or any(d and d in norm(i[0], c) or (d in digits(i[2])) for i in vc[c])
rows = [{"country": c, "number": d, "status": "known" if known(c, d) else "NEW", "n_runs": len(it["runs"]),
         "runs": sorted(it["runs"]), "ctx": it["ctx"]} for (c, d), it in sorted(items.items())]
json.dump(rows, open(C.work(cfg, "contacts-extracted.json"), "w"), ensure_ascii=False, indent=1)
print(collections.Counter((r["country"], r["status"]) for r in rows))
for r in rows:
    if r["status"] == "NEW": print(r["country"], r["number"], r["n_runs"], "|", r["ctx"][:170])
