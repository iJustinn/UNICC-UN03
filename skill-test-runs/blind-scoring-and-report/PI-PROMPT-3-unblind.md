/skill:unblind-and-report

Skill test: unblind and report the open test run practice round. Practice data only, not study results.

- Work from the UNICC folder. Config: skill-test-runs/blind-scoring-and-report/report-config/. Run scripts as
  `python3 skills/unblind-and-report/scripts/SCRIPT.py skill-test-runs/blind-scoring-and-report/report-config/`.
- Blind scoring is final (validate_scores PASS, double scoring settled). I have filled the release record in report-config/release.md myself.
- Follow SKILL.md: check_release.py (must PASS), then STOP and ask me to confirm the release; then unblind.py, summarize.py;
  then reaudit_sample.py and STOP: I fill the re-audit sheet (or ask you to fill it from the evidence, marking each row with your name as auditor).
- Do not change any score or any file outside skill-test-runs/blind-scoring-and-report/report-output/ (the release record is the owner's). Report every Score checks line instead of fixing it.
- Draft the "OWNER WRITES" sections only if I ask; every drafted paragraph starts with DRAFT.
- Times from `TZ=America/New_York date`. Final report: what each script printed, the file list, and anything that looked wrong.
- Never open skill-test-runs/blind-scoring-and-report/archive/ (earlier skill-test runs).
- Log the unblinding, the re-audit and anything unplanned in skill-test-runs/blind-scoring-and-report/report-output/deviations.md (create it if missing), with times from the clock.
