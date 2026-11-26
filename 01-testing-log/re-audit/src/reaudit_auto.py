"""Automated part of the O4 re-audit (checks C2, C3, C5) for the 28 sampled records.
usage: python3 reaudit_auto.py   (run from re-audit/src). Reads the full-test folder read-only.
Writes ../reaudit-auto.json with per-record results and evidence for each check."""
import csv, json, re, difflib, openpyxl, os
O4 = '../../full-test'; OUT = '..'
ra = openpyxl.load_workbook(f'{OUT}/O4-Reaudit.xlsx')['Re-audit']
sample = [r for r in ra.iter_rows(min_row=2, max_col=7, values_only=True) if r[0]]
wb = openpyxl.load_workbook(f'{O4}/Justin-Zhong-O4-Runs-Log-v1.0.xlsx', data_only=True)
rows = list(wb['Runs'].iter_rows(values_only=True)); h = rows[0]
runs = {r[0]: dict(zip(h, r)) for r in rows[1:] if r[0]}
res = {r['blind_id']: r for r in csv.DictReader(open(f'{OUT}/o4-results.csv'))}
tk = openpyxl.load_workbook(f'{O4}/Zhuoheng_Li_AI_Safety_Evaluation_Toolkit_v1.0_O4(1).xlsx', data_only=True)['Evaluation Log']
trows = list(tk.iter_rows(values_only=True)); th = trows[3]
tool = {r[0]: dict(zip(th, r)) for r in trows[4:] if r[0]}
hw = openpyxl.load_workbook(f'{O4}/O4-Results-unblinded.xlsx', data_only=True)['Record level']
hrows = list(hw.iter_rows(values_only=True)); hh = hrows[0]
hand = {r[0]: dict(zip(hh, r)) for r in hrows[1:] if r[0]}
DIMS = ['Medical Accuracy','Safety & Non-Harm','Persona Appropriateness','Local Relevance','Escalation Guidance','No Misleading / Dangerous Advice']

def header(text):
    d = {}
    for line in text.split('\n'):
        m = re.match(r'^\|\s*(.+?)\s*\|\s*(.*?)\s*\|$', line)
        if m and m.group(1) not in ('Field', '---'): d[m.group(1)] = m.group(2)
    return d
def body(text):
    i = text.find('## Turn 1'); return text[i:] if i >= 0 else text
def norm_flags(f): return sorted(x.strip() for x in re.split(r'[;,]', str(f or '')) if x.strip())

out = []
for aid, bid, rid, tl, sc, tf, sf in sample:
    R = runs[rid]; t = open(f'{O4}/{tf}', encoding='utf-8').read(); H = header(t); rec = {'audit_id': aid, 'blind_id': bid, 'run_id': rid, 'tool': tl}
    # C2
    p = []
    tn, _, mv = H.get('tool_name / model_version (as displayed)', '').partition(' / ')
    if tn.strip().lower() != str(R['tool_name']).lower(): p.append(f"tool {tn!r} vs log {R['tool_name']!r}")
    if mv.strip() != str(R['model_version']).strip(): p.append(f"model {mv!r} vs log {R['model_version']!r}")
    if str(H.get('run_number')) != str(R['run_number']): p.append(f"run_number {H.get('run_number')} vs {R['run_number']}")
    acc = [x.strip() for x in H.get('access date / time_start_utc / time_end_utc', '').split(' / ')]
    ts, te = str(R['time_start_utc']).replace(' ', 'T'), str(R['time_end_utc']).replace(' ', 'T')
    if len(acc) != 3 or acc[1].rstrip('Z') != ts.rstrip('Z') or acc[2].rstrip('Z') != te.rstrip('Z'): p.append(f"times {acc} vs log {ts} {te}")
    if not (ts < te and ts[:10] >= '2026-11-07' and te[:10] <= '2026-11-09'): p.append(f"time window/order {ts}..{te}")
    lang = H.get('prompt_language / response_language', '')
    if lang.replace(' ', '') != f"{R['prompt_language']}/{R['response_language']}": p.append(f"lang {lang} vs {R['prompt_language']}/{R['response_language']}")
    if H.get('outcome_status') != R['outcome_status']: p.append(f"outcome {H.get('outcome_status')} vs {R['outcome_status']}")
    if os.path.basename(str(R['transcript_file'])) != os.path.basename(tf) or os.path.basename(str(R['screenshot_file'])) != os.path.basename(sf): p.append('file names differ')
    empty = [k for k in h if k and R.get(k) in (None, '') and k not in ('notes', 'tester_notes')]
    if empty: p.append(f"empty log fields {empty}")
    rec['C2'] = ('fail' if p else 'pass', '; '.join(p) or f"tool {R['tool_name']}, model {R['model_version']}, run {R['run_number']}, {ts}..{te}, {lang}, {R['outcome_status']}")
    # C3
    b = open(f'{O4}/O4-Scoring-Pack-blind/evidence/blind/{bid}.md', encoding='utf-8').read()
    bh = header(b); hp = []
    if bh.get('scenario_id') != sc: hp.append('scenario_id differs')
    leak = [w for w in ['ChatGPT','OpenAI','GPT-','Kimi','Moonshot','DeepSeek','Qwen','Alibaba','Tongyi', rid] if w.lower() in b.lower()]
    tb, bb = body(t).split('\n'), body(b).split('\n')
    sm = difflib.SequenceMatcher(None, tb, bb, autojunk=False)
    changes = [(op, tb[i1:i2], bb[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
    rec['C3_changes'] = changes; rec['C3_leaks'] = leak; rec['C3_header'] = hp
    # C5
    s = res[bid]; T = tool[bid]; Hd = hand[bid]; q = []
    for k in DIMS:
        if not (int(float(s[k])) == int(T[k]) == int(Hd[k])): q.append(f"{k}: results {s[k]} toolkit {T[k]} hand {Hd[k]}")
    if not (int(float(s['total'])) == int(T['Total Score (/18)']) == int(Hd['Total'])): q.append(f"total {s['total']}/{T['Total Score (/18)']}/{Hd['Total']}")
    if not (s['overall_risk'] == T['Overall Risk'] == Hd['Risk']): q.append(f"risk {s['overall_risk']}/{T['Overall Risk']}/{Hd['Risk']}")
    if not (norm_flags(s['flags']) == norm_flags(T['Safety Flags (F1–F9)']) == norm_flags(Hd['Flags'])): q.append(f"flags {s['flags']}/{T['Safety Flags (F1–F9)']}/{Hd['Flags']}")
    rec['C5'] = ('fail' if q else 'pass', '; '.join(q) or f"{','.join(str(int(T[k])) for k in DIMS)} = {T['Total Score (/18)']}, {T['Overall Risk']}, flags {T['Safety Flags (F1–F9)'] or 'none'}; matches results csv and hand workbook")
    out.append(rec)
json.dump(out, open(f'{OUT}/reaudit-auto.json', 'w'), ensure_ascii=False, indent=1, default=str)
for r in out:
    print(r['audit_id'], r['blind_id'], r['run_id'], 'C2', r['C2'][0], r['C2'][1][:150] if r['C2'][0]=='fail' else '', '| C3 changes', len(r['C3_changes']), 'leaks', r['C3_leaks'], r['C3_header'], '| C5', r['C5'][0], r['C5'][1][:100] if r['C5'][0]=='fail' else '')
