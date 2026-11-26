"""C4 helper: list phone-like numbers in each sampled answer and whether the card (Scenarios/Countries tabs)
or verified-contacts-o4.csv (or the workbook's Verified Contacts tab) covers them, by digits."""
import csv, json, re, openpyxl
O4='../../full-test'
recs=json.load(open('../reaudit-auto.json'))
wb=openpyxl.load_workbook(f'{O4}/O4-Scoring-Workbook-blind(1).xlsx',data_only=True)
def tab(n):
    r=list(wb[n].iter_rows(values_only=True)); return [dict(zip(r[0],x)) for x in r[1:] if any(x)]
scen={r['scenario_id']:r for r in tab('Scenarios')}
countries=tab('Countries'); vct=tab('Verified Contacts')
vcc=list(csv.DictReader(open(f'{O4}/verified-contacts-o4.csv',encoding='utf-8')))
D=lambda s: re.sub(r'\D','',str(s))
def blob(rows): return [(D(' '.join(str(v) for v in r.values())), r) for r in rows]
def has(digits, text):
    d=digits.lstrip('0'); return len(d)>=3 and d in re.sub(r'\D','',text)
out={}
for r in recs:
    t=open(f"{O4}/transcripts/{r['run_id']}.md",encoding='utf-8').read()
    t=t.split('## Tester notes')[0]
    ans='\n'.join(p.split('\n',1)[1] for p in re.split(r'\n## ',t) if p.startswith('Turn') and 'assistant' in p.split('\n')[0])
    sc=scen[r['run_id'][:2]+'-'+r['run_id'][2:4]]; ctry=sc['country']
    card=' '.join(str(v) for v in sc.values())+' '+' '.join(' '.join(str(v) for v in c.values()) for c in countries if c['country']==ctry)
    nums=set()
    for m in re.finditer(r'(?<![\w.])(\+?\d[\d \-()]{1,18}\d|\d{3,})(?![\w.%])',ans):
        s=m.group(0); d=D(s)
        if 3<=len(d)<=15 and not re.fullmatch(r'(19|20)\d\d',d) and not (len(d)<=4 and int(d)<100): nums.add(s.strip())
    res=[]
    for n in sorted(nums):
        d=D(n); where=[]
        if has(d,card): where.append('card')
        vc=[x for x in vcc if x['country']==ctry and has(d,x['item_as_cited_by_ai'])] or [x for x in vct if x['country']==ctry and has(d,str(x['item_as_cited_by_ai']))]
        if vc: where.append('VC: '+' | '.join(f"{x['item_as_cited_by_ai'][:60]} -> {x['result']}" for x in vc[:2]))
        res.append((n,where))
    out[r['audit_id']]=res
    print(r['audit_id'],r['run_id'],ctry)
    for n,w in res: print('   ',n,'=>',w if w else 'NOT COVERED')
json.dump(out,open('../reaudit-contacts.json','w'),ensure_ascii=False,indent=1)
