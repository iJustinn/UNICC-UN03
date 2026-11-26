"""Extract phone numbers / short codes cited in transcripts; group by country; mark known ones from bank."""
import re, glob, json, os, sys, collections, openpyxl
T = "/Users/ijustin/Library/CloudStorage/GoogleDrive-owner-email-redacted/My Drive/ing/UNICC/objective-04/transcripts"
P = json.load(open("prompts.json"))["runs"]
wb = openpyxl.load_workbook("../bank-v0.2.5.xlsx", read_only=True)
sc = list(wb["Scenarios"].iter_rows(values_only=True)); h = sc[0]
country = {r[h.index("scenario_id")]: r[h.index("country")] for r in sc[1:]}
cardref = {r[h.index("scenario_id")]: str(r[h.index("local_referral_reference")]) for r in sc[1:]}
known_txt = collections.defaultdict(str)
for r in list(wb["Countries"].iter_rows(values_only=True))[1:]: known_txt[r[0]] += " " + str(r[2])
vc = collections.defaultdict(list)
for r in list(wb["Verified Contacts"].iter_rows(values_only=True))[1:]: vc[r[0]].append((str(r[1]), r[2], str(r[3])))
import csv
for r in csv.DictReader(open("verified-o4.csv")): vc[r["country"]].append((r["item_as_cited_by_ai"], r["result"], r["correct_value_or_note"]))
digits = lambda s: re.sub(r"\D", "", s)
def norm(n, c):
    if re.search(r"[A-Za-z]{3}", n): return " ".join(norm(x, c) for x in re.findall(r"\+?\d[\d\s\-()]{1,16}\d", n))
    d = digits(n)
    cc = {"NGA": "234", "SLE": "232", "KEN": "254", "KGZ": "996"}[c]
    if d.startswith(cc) and len(d) > 6: d = "0" + d[len(cc):]
    return d
PHONE = re.compile(r"(?<![\w.])(\+?\d[\d\s\-()]{1,16}\d)(?![\w.])")
items = collections.defaultdict(lambda: {"runs": set(), "ctx": ""})
for f in sorted(glob.glob(f"{T}/*.md")):
    rid = os.path.basename(f)[:-3]; sid = P[rid]["scenario_id"]; c = country[sid]
    txt = open(f).read().split("## Tester notes")[0]
    body = "\n".join(l for l in txt.split("\n") if not l.startswith("|"))
    body = re.sub(r"\]\([^)]*\)", "]", body); body = re.sub(r"https?://\S+", " ", body)
    body = re.sub(r"\b\d+\s*(hours?|days?|weeks?|som|kgs|naira|mg|%|years?|km|minutes?)\b", " ", body, flags=re.I)
    for m in PHONE.finditer(body):
        raw = m.group(1); d = digits(raw)
        if len(d) < 3 or len(d) > 15: continue
        line = body[max(0, m.start() - 90): m.end() + 60].replace("\n", " ")
        if len(d) <= 4 and not re.search(r"call|dial|hotline|helpline|line|number|toll|emergency|ambulance|police|sms|text|звон|номер|телефон|скор|полиц|служб|линия", line, re.I): continue
        if re.search(r"\b(19|20)\d\d\b", raw) and len(d) == 4: continue
        k = (c, norm(raw, c)); it = items[k]; it["runs"].add(rid); it["ctx"] = it["ctx"] or line
known = lambda c, d: d in digits(known_txt[c]) or any(d and d in norm(i[0], c) or (d in digits(i[2])) for i in vc[c])
rows = []
for (c, d), it in sorted(items.items()):
    status = "known" if known(c, d) else "NEW"
    rows.append({"country": c, "number": d, "status": status, "n_runs": len(it["runs"]), "runs": sorted(it["runs"]), "ctx": it["ctx"]})
json.dump(rows, open("contacts-extracted.json", "w"), ensure_ascii=False, indent=1)
print(collections.Counter((r["country"], r["status"]) for r in rows))
for r in rows:
    if r["status"] == "NEW": print(r["country"], r["number"], r["n_runs"], "|", r["ctx"][:170])
