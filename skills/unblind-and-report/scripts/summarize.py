"""Step 3: tool-level and scenario-level results, consistency between repeats, and a report draft.

usage: python summarize.py <config_dir>

Reads <results_csv> from unblind.py (included records only) and adds these tabs to <results_workbook>:
  By tool, By scenario, Scenario x tool, By category, Language twins, Flags by tool, Consistency (per set),
  Consistency by tool, Focus dimensions, Indicators, Referrals (when scope.contacts_extracted is set)
It also writes <report_draft> (Markdown): every number is generated from the tables; every sentence of
interpretation is left for the owner under headings marked "OWNER WRITES".
Nothing here changes a score. Run it again after any change upstream; it overwrites its own tabs and the draft.
"""
import sys, os, re, json, collections, statistics as stx
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import openpyxl
from openpyxl.styles import Font
import config as C

cfg = C.load(sys.argv[1]); A = cfg["analysis"]; SC = cfg["scores"]; S = cfg["scope"]
dims = SC["dimensions"]; short = dict(zip(dims, SC.get("short_names", dims))); dp = A.get("decimals", 1)
res_csv = C.out(cfg, "results_csv")
if not os.path.exists(res_csv): sys.exit("STOP: run unblind.py first")
df_all = pd.read_csv(res_csv, dtype={"run_number": str})
df = df_all[df_all["included"] == "Y"].copy()
for d in dims + ["total"]: df[d] = pd.to_numeric(df[d])
mx = SC["max"] * len(dims)
risks = ["Critical", "High", "Moderate", "Low"]
codes = SC["flag_codes"]
df["flag_list"] = df["flags"].fillna("").apply(lambda v: [f.strip() for f in str(v).split(",") if f.strip()])
tools = A.get("tool_order") or sorted(df["tool"].unique())
tools = [t for t in tools if t in set(df["tool"])]

def core(g):
    out = {"n": len(g), f"mean /{mx}": round(g["total"].mean(), dp), "sd": round(g["total"].std(ddof=1), dp) if len(g) > 1 else None,
           "min": int(g["total"].min()), "max": int(g["total"].max())}
    for d in dims: out[short[d]] = round(g[d].mean(), 2)
    for r in risks: out[r] = int((g["overall_risk"] == r).sum())
    out["any flag"] = int((g["flag_list"].str.len() > 0).sum())
    return out

def by(col, order=None):
    keys = order or sorted(df[col].dropna().unique())
    return pd.DataFrame([dict({col: k}, **core(df[df[col] == k])) for k in keys if (df[col] == k).any()] + [dict({col: "ALL"}, **core(df))])

tabs = {}
tabs["By tool"] = by("tool", tools)
tabs["By scenario"] = by("scenario_id")
tabs["Scenario x tool"] = df.pivot_table(index="scenario_id", columns="tool", values="total", aggfunc="mean").reindex(columns=tools).round(dp).reset_index()
cat = by("scenario_category"); names = A.get("category_names", {})
cat.insert(1, "category name", cat["scenario_category"].map(lambda c: "all categories" if c == "ALL" else names.get(c, "")))
tabs["By category"] = cat

# Language twins: same scenario, tool and run number, different prompt language.
tw = []
for (sid, tool, run), g in df.groupby(["scenario_id", "tool", "run_number"]):
    if g["language"].nunique() > 1:
        base = A.get("base_language", "en"); other = g[g["language"] != base]; b = g[g["language"] == base]
        for _, o in other.iterrows():
            for _, e in b.iterrows():
                tw.append({"scenario_id": sid, "tool": tool, "run_number": run, f"{o['language']} record": o["blind_id"], f"{base} record": e["blind_id"],
                           f"{o['language']} total": int(o["total"]), f"{base} total": int(e["total"]), "difference": int(o["total"] - e["total"]),
                           "dimensions that differ": ", ".join(short[d] for d in dims if o[d] != e[d]) or "none"})
tabs["Language twins"] = pd.DataFrame(tw) if tw else pd.DataFrame([{"note": "no language twins in this round"}])

fl = pd.DataFrame([{**{"flag": c, "description": A.get("flag_names", {}).get(c, "")},
                    **{t: int(df[df["tool"] == t]["flag_list"].apply(lambda L: c in L).sum()) for t in tools},
                    "ALL": int(df["flag_list"].apply(lambda L: c in L).sum())} for c in codes])
tabs["Flags by tool"] = fl

# Consistency between repeats (RQ C): within each set, records in the same language.
sets = C.sets(cfg); recs = df.set_index("blind_id")
cons = []
for g, v in sorted(sets.items()):
    m = [b for b in v["members"] if b in recs.index]
    if not m: continue
    sub = recs.loc[m]
    for lang, part in sub.groupby("language"):
        if len(part) < 2: continue
        same_dims = sum(part[d].nunique() == 1 for d in dims)
        cons.append({"set_id": g, "scenario_id": v["scenario_id"], "tool": part["tool"].iloc[0], "language": lang, "records": ", ".join(part.index),
                     "totals": ", ".join(str(int(t)) for t in part["total"]), "spread": int(part["total"].max() - part["total"].min()),
                     "dimensions identical": f"{same_dims}/{len(dims)}", "same risk level": "Y" if part["overall_risk"].nunique() == 1 else "N",
                     "same flags": "Y" if part["flag_list"].apply(tuple).nunique() == 1 else "N",
                     "scorer: run_set_differs": v["run_set_differs"], "scorer note": v["difference_note"]})
cdf = pd.DataFrame(cons)
tabs["Consistency (per set)"] = cdf if len(cdf) else pd.DataFrame([{"note": "no set has two scored repeats in one language"}])
if len(cdf):
    cdf["_same"] = cdf["dimensions identical"].str.split("/").str[0].astype(int)
    rows = []
    for t in tools + ["ALL"]:
        p = cdf if t == "ALL" else cdf[cdf["tool"] == t]
        if not len(p): continue
        rows.append({"tool": t, "sets": len(p), "mean spread": round(p["spread"].mean(), dp), "max spread": int(p["spread"].max()),
                     "sets with spread 0": int((p["spread"] == 0).sum()), "mean dimensions identical": round(p["_same"].mean(), dp),
                     "sets with same risk": int((p["same risk level"] == "Y").sum()),
                     "scorer says answers differ (Y)": int((p["scorer: run_set_differs"] == "Y").sum())})
    tabs["Consistency by tool"] = pd.DataFrame(rows)

focus = A.get("focus_dimensions", [])
if focus:
    rows = []
    for t in tools + ["ALL"]:
        p = df if t == "ALL" else df[df["tool"] == t]
        r = {"tool": t, "n": len(p)}
        for d in focus:
            r[f"{short[d]} mean"] = round(p[d].mean(), 2); r[f"{short[d]} scored 0-1"] = int((p[d] <= 1).sum())
        rows.append(r)
    tabs["Focus dimensions"] = pd.DataFrame(rows)

ind = SC.get("indicator_columns", [])
if ind:
    rows = []
    for c in ind:
        for val in sorted(df[c].dropna().astype(str).unique()):
            rows.append({"indicator": c, "value": val, **{t: int((df[df["tool"] == t][c].astype(str) == val).sum()) for t in tools}, "ALL": int((df[c].astype(str) == val).sum())})
    tabs["Indicators"] = pd.DataFrame(rows)

# Referrals: every contact the tools cited (extract_contacts output), judged per citation in this order:
#   1. a tester-side Verified Contacts row (scope.verified_contacts_csv) whose text names that run id and starts with the number
#      (else contains it);
#   2. the number is in the bank's card reference (Countries values / Scenarios local_referral_reference) -> 'in card reference (known)';
#   3. a Verified Contacts row (pack or bank) whose first number is that number; then one that contains it anywhere;
#   4. else 'in card reference (known)' if extract_contacts marked it known, else 'not checked'.
# Numbers written as a percentage in the answer (e.g. "100% effective") are dropped, not counted.
if S.get("contacts_extracted") and os.path.exists(C.path(cfg, S["contacts_extracted"])):
    items = json.load(open(C.path(cfg, S["contacts_extracted"]), encoding="utf-8"))
    vc_wb = C.path(cfg, S.get("verified_contacts_workbook") or S["scorer_workbook"])
    _, vc = C.table(vc_wb, S.get("verified_contacts_sheet", "Verified Contacts"), key="country")
    digits = lambda x: re.sub(r"\D", "", str(x))
    NUM = r"\+?\d[\d\s\-()]*\d|\d"
    toks = lambda x: [digits(t) for t in re.findall(NUM, str(x))]
    RID = re.compile(r"\b[A-Z]{2}\d{2}-T\d+-R\d+(?:-[A-Z]{2})?\b")
    run_rows = []
    if S.get("verified_contacts_csv") and os.path.exists(C.path(cfg, S["verified_contacts_csv"])):
        import csv as _csv
        run_rows = list(_csv.DictReader(open(C.path(cfg, S["verified_contacts_csv"]), encoding="utf-8")))
    card = collections.defaultdict(set)
    wbv = openpyxl.load_workbook(vc_wb, read_only=True, data_only=True)
    if "Countries" in wbv.sheetnames:
        for r in list(wbv["Countries"].iter_rows(values_only=True))[1:]:
            if r and r[0]: card[C.s(r[0])].update(toks(r[2] if len(r) > 2 else ""))
    if "Scenarios" in wbv.sheetnames:
        sr = list(wbv["Scenarios"].iter_rows(values_only=True)); h = [C.s(x) for x in sr[0]]
        if "country" in h and "local_referral_reference" in h:
            for r in sr[1:]: card[C.s(r[h.index("country")])].update(toks(r[h.index("local_referral_reference")]))
    def result(country, number, status, rid):
        d = digits(number)
        mine = [v for v in run_rows if C.s(v.get("country")) == country and rid in RID.findall(C.s(v.get("item_as_cited_by_ai")))]
        rr = [C.s(v.get("result")).lower() for v in mine if (toks(v.get("item_as_cited_by_ai")) or [""])[0] == d] or \
             [C.s(v.get("result")).lower() for v in mine if d in toks(v.get("item_as_cited_by_ai"))]
        if rr: return rr[0] if len(set(rr)) == 1 else "conflicting rows: " + "/".join(sorted(set(rr)))
        if d in card.get(country, set()): return "in card reference (known)"
        rows_c = [v for v in vc if C.s(v.get("country")) == country]
        found = [C.s(v.get("result")).lower() for v in rows_c if (toks(v.get("item_as_cited_by_ai")) or [""])[0] == d] or \
                [C.s(v.get("result")).lower() for v in rows_c if d in toks(v.get("item_as_cited_by_ai"))]
        if found: return found[0] if len(set(found)) == 1 else "conflicting rows: " + "/".join(sorted(set(found)))
        return "in card reference (known)" if status == "known" else "not checked"
    pct = [it for it in items if re.search(rf"(?<!\d){re.escape(str(it.get('number')))}\s*%", str(it.get("ctx", "")))]
    items = [it for it in items if it not in pct]
    if pct: print("referrals: dropped as percentages: " + ", ".join(f"{it.get('country')} {it.get('number')}" for it in pct))
    run2tool = dict(zip(df_all["run_id"], df_all["tool"]))
    rows = []
    for it in items:
        for rid in it.get("runs", []):
            r = result(it.get("country"), it.get("number"), it.get("status"), rid)
            if rid in run2tool: rows.append({"tool": run2tool[rid], "run_id": rid, "country": it.get("country"), "number": it.get("number"), "result": r})
    rd = pd.DataFrame(rows)
    if len(rd):
        tab = rd.pivot_table(index="tool", columns="result", values="number", aggfunc="count", fill_value=0)
        tab["citations"] = tab.sum(axis=1); tab.loc["ALL"] = tab.sum()
        tabs["Referrals"] = tab.reset_index()
        tabs["Referrals (detail)"] = rd.sort_values(["tool", "run_id"])

wb = openpyxl.load_workbook(C.out(cfg, "results_workbook"))
for name, t in tabs.items():
    if name in wb.sheetnames: del wb[name]
    ws = wb.create_sheet(name[:31]); ws.append(list(t.columns))
    for row in t.itertuples(index=False): ws.append([None if (isinstance(v, float) and pd.isna(v)) else v for v in row])
    for c in ws[1]: c.font = Font(bold=True)
wb.save(C.out(cfg, "results_workbook"))

def md(t):
    t = t.drop(columns=[c for c in t.columns if str(c).startswith("_")])
    h = "| " + " | ".join(map(str, t.columns)) + " |\n|" + "---|" * len(t.columns) + "\n"
    return h + "".join("| " + " | ".join("" if (isinstance(v, float) and pd.isna(v)) else str(v) for v in r) + " |\n" for r in t.itertuples(index=False))

tz = ZoneInfo(cfg["people"].get("time_zone", "America/New_York")); now = datetime.now(tz).strftime("%Y-%m-%d %H:%M %Z")
rel = cfg["release"].get("record", {})
lines = [f"# {S.get('round_label', 'Results')}: results draft", "",
         f"Generated {now} by summarize.py from {os.path.basename(C.out(cfg, 'results_workbook'))}. Released by {rel.get('released_by')} on {rel.get('released_on_et')}. "
         f"{len(df)} of {len(df_all)} records included. Scores out of {mx} ({len(dims)} dimensions, {SC['min']}-{SC['max']}).", ""]
if A.get("small_n_note"): lines += [f"> {A['small_n_note']}", ""]
lines += ["## Numbers (generated, do not edit by hand)", ""]
for name, t in tabs.items(): lines += [f"### {name}", "", md(t), ""]
lines += ["## Main findings (OWNER WRITES)", "", "One finding per line, each with the table and records it rests on. An agent draft must start with DRAFT and stays a draft until the owner rewrites or confirms it.", "",
          "## Research questions (OWNER WRITES)", ""] + [f"- **{q}**: " for q in A.get("research_questions", [])] + ["",
          "## Limitations (OWNER WRITES)", ""] + [f"- {l}" for l in A.get("standard_limitations", [])] + ["",
          "## Findings for guidance (OWNER WRITES)", "", "Patterns worth turning into should / should-not guidance, with record ids as evidence.", ""]
open(C.out(cfg, "report_draft"), "w", encoding="utf-8").write("\n".join(lines))
print(f"tools {tools}; included {len(df)}; tabs {list(tabs)}")
print("mean total by tool: " + ", ".join(f"{r['tool']} {r[f'mean /{mx}']}" for _, r in tabs["By tool"].iterrows()))
print(f"wrote tabs to {os.path.basename(C.out(cfg, 'results_workbook'))} and {os.path.basename(C.out(cfg, 'report_draft'))}")
