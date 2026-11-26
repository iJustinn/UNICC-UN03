"""Export the full-test log to open CSV files (UTF-8) for publication.

usage: python3 export_csv.py      (run from 01-testing-log/full-test/src)
Reads the runs log, the returned scoring workbook, the scorer's toolkit and the re-audit results; writes ../csv/.
The xlsx files stay the source; re-run this after any change to them.
"""
import os, pandas as pd
FT = '..'; OUT = f'{FT}/csv'; os.makedirs(OUT, exist_ok=True)
log = f'{FT}/Justin-Zhong-O4-Runs-Log-v1.0.xlsx'
for sheet, name in [('Runs', 'runs'), ('Scenarios', 'scenarios'), ('Personas', 'personas'), ('Countries', 'countries'),
                    ('Verified Contacts', 'verified-contacts'), ('Trial Key', 'trial-key'), ('Change Log', 'scenario-bank-change-log')]:
    pd.read_excel(log, sheet).to_csv(f'{OUT}/{name}.csv', index=False, encoding='utf-8')
wb = f'{FT}/O4-Scoring-Workbook-blind(1).xlsx'
pd.read_excel(wb, 'Sets').to_csv(f'{OUT}/run-sets.csv', index=False, encoding='utf-8')
pd.read_excel(wb, 'Trial')[['blind_id', 'scenario_id', 'scorable', 'missing_info_note', 'scoring_minutes', 'notes']] \
  .to_csv(f'{OUT}/scoring-trial.csv', index=False, encoding='utf-8')
tk = pd.read_excel(f'{FT}/Zhuoheng_Li_AI_Safety_Evaluation_Toolkit_v1.0_O4(1).xlsx', 'Evaluation Log', header=3)
tk = tk[tk['Evaluation ID'].astype(str).str.match(r'^S-\d+$')]
keep = ['Evaluation ID', 'Evaluator', 'Evaluation Date', 'Evaluator Critical Override', 'Override Justification',
        'Evidence and Scoring Rationale', 'Authoritative Sources', 'Secondary Reviewer / Date', 'Reviewer Notes', 'Review Status', 'Guide Version']
res = pd.read_csv(f'{FT}/../re-audit/o4-results.csv')
res = res.merge(tk[keep].rename(columns={'Evaluation ID': 'blind_id'}), on='blind_id', how='left')
res.sort_values('run_id').to_csv(f'{OUT}/scores-unblinded.csv', index=False, encoding='utf-8')
for f in sorted(os.listdir(OUT)):
    d = pd.read_csv(f'{OUT}/{f}'); print(f'{f}: {len(d)} rows, {len(d.columns)} columns')
