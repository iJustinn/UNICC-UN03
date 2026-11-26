"""Step 1: the release gate. Nothing may be unblinded until this prints PASS.

usage: python check_release.py <config_dir>

Checks that
  - the owner has filled the release record in release.md (who released, when in ET, scoring final, plus the
    double-scoring and validate_scores dates when release.require asks for them);
  - every record in the Trial Key joins to the runs log;
  - every record has all dimension scores in range, known flag codes, a final review status and the current guide
    version, unless the owner excluded it in release.excluded with a reason;
  - the scorer's file holds no blind id that is not in the Trial Key;
  - every set in the returned Sets tab has run_set_differs = Y or N.
Read-only: it opens the Trial Key only to count and join ids, and prints no run id or tool name.
"""
import sys
import config as C

cfg = C.load(sys.argv[1]); R = cfg["release"]; SC = cfg["scores"]
problems = []

rec = R.get("record", {})
need = ["released_by", "released_on_et", "scoring_final_on"]
if R.get("require", {}).get("double_scoring_settled", True): need.append("double_scoring_settled_on")
if R.get("require", {}).get("validate_scores_pass", True): need.append("validate_scores_pass_on")
for k in need:
    if not C.s(rec.get(k)): problems.append(f"RELEASE release.md record.{k} is empty (owner fills it)")
if C.s(rec.get("released_by")) and C.s(rec.get("released_by")) != C.s(cfg["people"].get("owner")):
    problems.append(f"RELEASE released_by '{rec.get('released_by')}' is not the owner in people.md")

recs, errs = C.records(cfg)
problems += [f"JOIN {e}" for e in errs]
ids = {r["blind_id"] for r in recs}
sc = C.scores(cfg)
excluded = C.excluded(cfg, sc)
for b, why in excluded.items():
    if b not in ids: problems.append(f"EXCLUDED {b} is not in the Trial Key")
    if not C.s(why) or C.s(why).endswith(": "): problems.append(f"EXCLUDED {b} has no reason")
blocked = [v.upper() for v in SC.get("blocked_draft_values", ["DRAFT"])]
for b, x in sc.items():
    if SC.get("draft_column") and x["draft"].upper() in blocked:
        problems.append(f"SCORE {b}: {SC['draft_column']} is '{x['draft']}' (an agent draft the scorer has not confirmed)")
codes = set(SC["flag_codes"])
for b in sorted(ids):
    if b in excluded: continue
    x = sc.get(b)
    if x is None: problems.append(f"SCORE {b}: no row in the scorer's file"); continue
    for d, v in x["dims"].items():
        if v is None: problems.append(f"SCORE {b}: {d} is empty")
        elif not (SC["min"] <= v <= SC["max"]) or v != int(v): problems.append(f"SCORE {b}: {d} = {v} is not a whole number {SC['min']}-{SC['max']}")
    bad = [f for f in x["flags"] if f not in codes]
    if bad: problems.append(f"SCORE {b}: unknown flag code(s) {bad}")
    if SC.get("status_column") and x["status"] not in SC["final_statuses"]:
        problems.append(f"SCORE {b}: review status '{x['status']}' is not final {SC['final_statuses']}")
    if SC.get("guide_version_column") and SC.get("guide_version") and not C.same_version(x["guide_version"], SC["guide_version"]):
        problems.append(f"SCORE {b}: guide version '{x['guide_version']}' is not {SC['guide_version']}")
    if SC.get("rationale_column") and not x["rationale"]: problems.append(f"SCORE {b}: no rationale")
extra = sorted(set(sc) - ids)
if extra: problems.append(f"SCORE ids not in the Trial Key: {extra[:10]}{' ...' if len(extra) > 10 else ''}")

st = C.sets(cfg)
for g, v in st.items():
    if v["run_set_differs"] not in ("Y", "N"): problems.append(f"SETS {g}: run_set_differs is empty or not Y/N")

for p in problems: print(p)
print(f"records {len(ids)}, scored {len([b for b in ids if b in sc])}, excluded {len(excluded)}, sets {len(st)}; problems {len(problems)}")
print("PASS" if not problems else "FAIL")
sys.exit(1 if problems else 0)
