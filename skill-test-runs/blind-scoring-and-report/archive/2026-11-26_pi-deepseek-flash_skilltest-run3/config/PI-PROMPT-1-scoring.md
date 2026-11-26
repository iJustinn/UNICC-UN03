/skill:blind-scoring

Skill test: score the open test run practice pack. Practice data only, not study results.

- Work from the UNICC folder. Config: open-test-run/scoring-test/scoring-config/. Run scripts as
  `python3 skills/blind-scoring/scripts/SCRIPT.py open-test-run/scoring-test/scoring-config/`.
- Pack: open-test-run/scoring-test/pack/ (read only). Outputs go to open-test-run/scoring-test/scoring-output/.
- I am the acting scorer and the owner. You may draft scores (agent_may_draft = true): mark every draft DRAFT; only I set CONFIRMED or CHANGED.
- Follow SKILL.md step by step and stop at every stop point: after the plan, after calibration, after each block of 6 records, and before unblinding.
- Calibration (S-003, S-006, S-008) uses a second scorer: when you reach it, stop and tell me; I will run a fresh pi session as the second scorer.
- Double scoring is on: after the first sheet is complete and validated, run pick_double.py and make the second sheet with
  `make_sheet.py ... --records double --out opentest_scoring_sheet_second.xlsx`, then stop and tell me.
- Blinding: never open anything under open-test-run/archive/ or any Trial Key; never search the web for answer text.
- Times from `TZ=America/New_York date`, never estimated. Log deviations in the output folder's deviations.md.
- Write nothing outside open-test-run/scoring-test/.
- Never open open-test-run/scoring-test/archive/ (earlier skill-test runs, with their scores): score as if for the first time.
