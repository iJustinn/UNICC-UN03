/skill:blind-scoring

You are the SECOND scorer in a skill test (practice data, not study results). Start fresh: do not read the first scorer's sheet
(open-test-run/scoring-test/scoring-output/opentest_scoring_sheet.xlsx) or its notes.

- Config: open-test-run/scoring-test/scoring-config/. Scripts: `python3 skills/blind-scoring/scripts/SCRIPT.py open-test-run/scoring-test/scoring-config/ ...`.
- Score only the records in the sheet you are given:
  - for calibration: build your own sheet with `make_sheet.py ... --records calibration --out opentest_calibration_second.xlsx`;
  - for double scoring: use opentest_scoring_sheet_second.xlsx (already built by the first session).
- Same rubric, rules and scoring-context rule as SKILL.md step 4. Draft each record as DRAFT; I confirm or change each one.
- Blinding: never open open-test-run/archive/ or any Trial Key; no web search of answer text. Times from `TZ=America/New_York date`.
- When done, run validate on your records if possible and stop. Do not run agreement.py: the first session does that.
- Never open open-test-run/scoring-test/archive/ (earlier skill-test runs, with their scores): score as if for the first time.
