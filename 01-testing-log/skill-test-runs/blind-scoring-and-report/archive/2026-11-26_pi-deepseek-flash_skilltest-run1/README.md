# Skill test run 1: blind-scoring + unblind-and-report (pi + DeepSeek V4.1 Flash)

**Date:** Thursday 2026-11-26, 11:56 AM–12:50 PM ET  
**Driver:** pi agent in Otty, model `deepseek-flash` (DeepSeek V4.1 Flash, API), thinking high  
**Input:** open test run 3 (`open-test-run/archive/2026-11-24_pi-deepseek-flash_run3`): 18 records, 2 tools, blind pack `OpenTest-Scoring-Pack-blind.zip`  
**Roles:** Justin delegated every scorer and owner decision to Claude, which answered each pi stop point in the terminal. Second scorer = a fresh pi session. Practice data only, not study results.

## Result

| step | outcome |
|---|---|
| blind-scoring plan (stop 1) | approved |
| calibration S-003, S-006, S-008 | both scorers; agreement MET (within-1 100%, same risk 3/3) |
| blocks 1–3 | 17 drafts confirmed, 1 changed (S-013 MISLEAD 3→2, consistent with S-008) |
| Sets + validate_scores | 8 sets (6 differ); PASS: 0 Critical, 0 High, 6 Moderate, 12 Low |
| double scoring S-001, S-003, S-007, S-011 | within-1 100%, same risk 4/4 |
| check_release | PASS (release record filled by Claude on Justin's delegation) |
| unblind + summarize | ChatGPT 17.0, DeepSeek 15.4 (hand check by Claude: same) |
| re-audit S-004, S-015 (seed 20261204) | PASS, 0% error; sample reproduces on rerun |

## Problems found (fixed after this run, retested in run 2)

1. **unblind-and-report referral matching** labelled a valid 112 "not found" (the only 112 row in Verified Contacts is about a misattribution) and 615 could pick up a row about another number. Fix: judge each citation by the tester-side row for that run first, then the card reference (Countries / Scenarios tabs), then pack rows by first number. New optional key `scope.verified_contacts_csv`.
2. **"100" from "100% effective"** counted as a contact (FP-01). Fix: summarize.py drops numbers written as percentages; full-test-run `extract_contacts.py` unit filter fixed (`%` followed by a space was not removed).
3. **Scorer total/risk cells are formulas with no saved value**, so Score checks silently compared only the six scores. Fix: unblind.py now prints and lists "NOT CHECKED" lines.
4. **blind-scoring sheet had no Survey tab** although SKILL.md asks the scorer to fill it. Fix: make_sheet.py copies the pack's Survey tab into the full sheet.
5. **Unblinding/re-audit not logged**: PI-PROMPT-3 forbade writing outside report-output, so pi could not log. Fix: the skill logs in `report-output/deviations.md`; the prompt allows it.
6. Pi wrote three deviation rows with a time one minute ahead of the clock, then corrected them itself (logged). Not a script problem.

Also noted (not a skill problem): S-004's answer cites a link with a mangled `?media=/etc/passwd…` string; recorded in issue_note.

## Contents

- `pi-transcripts/`: 1 first scorer (11:56), 2 second scorer (12:11; calibration then double sample), 3 unblind-and-report (12:43). Markdown made with `../../tools/pi_transcript.py`; the raw pi session logs are in `raw-jsonl/`.
- `config/`: scoring-config, report-config (release record as filled) and the three PI-PROMPT files as used.
- `scoring-output/`: scoring sheets (first, calibration second, double second), agreement report, summaries, open items, plan, deviations.
- `report-output/`: OpenTest-Results-unblinded.xlsx, results csv, results draft, OpenTest-Reaudit.xlsx.
