"""Step 6: rebuild the runs log's Verified Contacts tab = bank rows + this run's verified contacts (idempotent).

usage: python merge_contacts.py <config_dir>
Reads <output_dir>/<verification.csv_name>; labels new rows with verification.first_seen_label.
"""
import sys, csv, re
import openpyxl
import config as C

cfg = C.load(sys.argv[1]); S = cfg["scope"]; VER = cfg["verification"]
bank = list(openpyxl.load_workbook(C.path(cfg, S["scenario_bank"]), read_only=True)["Verified Contacts"].iter_rows(values_only=True))
log = C.runs_log(cfg)
wb = openpyxl.load_workbook(log); ws = wb["Verified Contacts"]
ws.delete_rows(1, ws.max_row)
for r in bank: ws.append(list(r))
for d in csv.DictReader(open(C.out(cfg, VER["csv_name"]))):
    ws.append([d["country"], d["item_as_cited_by_ai"], d["result"], d["correct_value_or_note"], d["source"],
               d["checked_on"], VER.get("first_seen_label", S.get("run_label", ""))])
wb.save(log); print("Verified Contacts rows", ws.max_row - 1)
import os
dc = VER.get("double_check_csv_name")
if dc and not os.path.exists(C.out(cfg, dc)):
    print(f"WARNING no double check: {dc} not found in output_dir. verification.md requires an independent second pass "
          "before the blind pack; the run is not done until it exists (or the owner waives it in deviations.md).")
for d in csv.DictReader(open(C.out(cfg, VER["csv_name"]))):
    if d["result"] == "verified" and d["source"] and not re.search(VER.get("official_source_regex", r"(?i)\.gov|\.gov\.|who\.int|unfpa|unicef|ministry|health\.|\.org/"), d["source"]):
        print(f"CHECK SOURCE {d['country']} {d['item_as_cited_by_ai'][:50]!r}: 'verified' but no official domain in source -> tier 2/3? {d['source'][:90]}")
