/skill:blind-scoring

Skill test: score the open test run practice pack. Practice data only, not study results.

- Work from the UNICC folder. Config: skill-test-runs/blind-scoring-and-report/scoring-config/. Run scripts as
  `python3 skills/blind-scoring/scripts/SCRIPT.py skill-test-runs/blind-scoring-and-report/scoring-config/`.
- Pack: skill-test-runs/blind-scoring-and-report/pack/ (read only). Outputs go to skill-test-runs/blind-scoring-and-report/scoring-output/.
- I am the acting scorer and the owner. You may draft scores (agent_may_draft = true): mark every draft DRAFT; only I set CONFIRMED or CHANGED.
- Follow SKILL.md step by step and stop at every stop point: after the plan, after calibration, after each block of 6 records, and before unblinding.
- Calibration (S-003, S-006, S-008) uses a second scorer: when you reach it, stop and tell me; I will run a fresh pi session as the second scorer.
- Double scoring is on: after the first sheet is complete and validated, run pick_double.py and make the second sheet with
  `make_sheet.py ... --records double --out opentest_scoring_sheet_second.xlsx`, then stop and tell me.
- Blinding: never open anything under skill-test-runs/full-test-run/archive/ or any Trial Key; never search the web for answer text.
- Times from `TZ=America/New_York date`, never estimated. Log deviations in the output folder's deviations.md.
- Write nothing outside skill-test-runs/blind-scoring-and-report/.
- Never open skill-test-runs/blind-scoring-and-report/archive/ (earlier skill-test runs, with their scores): score as if for the first time.
